; two.inc: what game.inc asks for from another slice: the sums for a birthday, which lines each page has, the menu, and
; how two beasts are. FarX, in the fixed slice, comes here with X = which, and each of the four ends with jmp FarBack.
        txa
        beq Sums
        dex
        bne .2
        jmp SetPage
.2      dex
        beq Menu
        jsr Relation
        jmp FarBack
FX_SUMS = 0
FX_PAGE = 1
FX_MENU = 2
FX_REL  = 3                     ; to Y: 0 the same beast, 1 friends, 2 one of the six pairs, 3 opposites, 4 none of these

; Menu: what comes after a reading.
        SUBROUTINE
Menu    ldx #4
.l      txa
        clc
        adc #W_WHAT
        sta lw,x
        dex
        bpl .l
        lda #SL_WORDS
        sta ls
        sta ls+1
        sta ls+2
        lda #$1F
        sta dl
        lda #0
        sta lhalf
        jmp FarBack

; ---------------------------------------------------------------- the sums
; YearNow: A = this year's byte of YearTab: the New Year's day in bits 0 to 5, counted from 1 January, and
; the start of spring in 6 and 7, from 3 February. Changes X and Y.
        SUBROUTINE
YearNow lda #<YearTab
        clc
        adc yr
        sta sptr
        lda #>YearTab
        adc #0
        sta sptr+1
        lda #SL_PICS+1
        sta dslice
        ldy #0
        jmp Peek

Sums    lda day
        ldx mon                 ; bi: the day of the year, from 0. After February any large number will do
        dex
        beq .jan
        dex
        beq .feb
        lda #225
.feb    clc
        adc #31
        bcc .jan
        lda #$FF
.jan    sec
        sbc #1
        sta bi
        jsr YearNow
        sta bj
        and #$3F                ; before the New Year?
        tay
        lda #0
        sta flags
        cpy bi
        beq .in
        bcc .in
        inc flags
.in     lda bj                  ; and before the start of spring?
        asl
        rol
        rol
        and #3
        clc
        adc #33
        cmp bi
        beq .late
        bcs .soon
.late   lda flags               ; no: another beast if it is before the New Year
        beq .same
        bne .other
.soon   lda flags               ; yes: another if it is not
        bne .same
.other  lda flags
        ora #2
        sta flags
.same   lda yr
        clc
        adc #25
        sta cyr
        lda flags
        lsr
        lda yr
        bcc .full
        dec cyr
        sbc #1                  ; 1899 is -1, and right again once 36 is added
.full   clc
        adc #36                 ; 1900 was the 37th year of its sixty
.m60    cmp #60
        bcc .got
        sbc #60
        bcs .m60                ; always
.got    pha
        jsr FSplit
        sta stem
        pla
.m12    cmp #12
        bcc .beast
        sbc #12
        bcs .m12                ; always
.beast  sta beast
        jmp FarBack

; Split: A, under 100, as tens in X and units in A. game.inc has one too.
        SUBROUTINE
FSplit  ldx #0
.t      cmp #10
        bcc .out
        sbc #10
        inx
        bne .t
.out    rts

; ---------------------------------------------------------------- the pages
; SetPage: which lines page `page` has.
        SUBROUTINE
SetPage lda #$1E
        sta dl
        lda #0
        sta lhalf
        ldx flags
        lda LastPage,x
        bit mode
        bpl .single
        lda #2                  ; two people: three pages
        bne .last               ; always
.single bvc .last
        lda #0                  ; a friend comes next: only the first page
.last   sta lastpg
        ldy #W_ON
        cmp page
        bne .f
        ldy #W_NEXT
        bit mode
        bvc .f
        ldy #W_SOON
.f      sty lw+4
        bit mode
        bpl .you
        jmp Pair
.you
        ldx #SL_SAYS1
        lda page
        bne .1
; the first: the element, and the mat or the New Year
        stx ls
        stx ls+1
        lda #SL_WORDS
        sta ls+2
        lda #W_BLANK
        sta lw+3
        lda stem
        clc
        adc #L_PAIR
        sta lw+1
        lda flags
        lsr
        bcs .mat
        jsr NewYear
        sta lw+2
        jmp FarBack
.mat    jsr After
        clc
        adc #L_MAT
        sta lw+2
        jmp FarBack
.1      cmp #3
        bcs .3
        lsr                     ; 1 what it is good at, 2 the trouble: the carry is set for 1
        lda beast
        php
        asl
        adc beast               ; three times
        asl                     ; and six
        plp
        bcs .good
        adc #3
.good   ldx #SL_SAYS0
        bne .three              ; always
.3      bne .4
        lda stem                ; the element: three lines each
        lsr
        sta bi
        asl
        adc bi
.three  stx ls
        stx ls+1
        stx ls+2
        sta lw+1
        clc
        adc #1
        sta lw+2
        adc #1
        sta lw+3
        jmp FarBack
.4      cmp #5
        beq .spring
        lda flags
        lsr
        bcc .spring
; born before the New Year
        stx ls
        stx ls+2
        jsr NewYear
        sta lw+1
        lda #SL_WORDS
        sta ls+1
        lda #W_CAME
        sta lw+2
        jsr After
        clc
        adc #L_NOT
        sta lw+3
        jmp FarBack
; another beast, for those who begin the year in spring
.spring lda #SL_WORDS
        sta ls
        sta ls+1
        lda #SL_SAYS0
        sta ls+2
        lda #W_COUNT
        sta lw+1
        jsr YearNow
        asl
        rol
        rol
        and #3
        clc
        adc #W_SPRING3
        sta lw+2
        lda flags
        lsr
        bcs .next
        ldx beast               ; the one before
        bne .b
        ldx #12
.b      dex
        txa
        jmp .w
.next   jsr After
.w      clc
        adc #L_WOULD
        sta lw+3
        jmp FarBack

LastPage .byte 3, 4, 4, 5       ; by flags

; NewYear: the line that says when it was. After: the beast after yours.
NewYear jsr YearNow
        and #$3F
        clc
        adc #L_NEWYEAR-20
        rts
After   ldx beast
        inx
        cpx #12
        bne .a
        ldx #0
.a      txa
        rts

; ---------------------------------------------------------------- two people
; Relation: how your beast and your friend's are, in Y.
        SUBROUTINE
Relation
        ldy #K_BEAST
        jsr Kept
        sta bi
        clc
        adc beast
        ldy #2
        cmp #1                  ; the six pairs add up to 1 or to 13
        beq .r
        cmp #13
        beq .r
        lda beast
        sec
        sbc bi
        bcs .d
        adc #12
.d      ldy #0
        cmp #0
        beq .r
        iny
        cmp #4
        beq .r
        cmp #8
        beq .r
        ldy #3
        cmp #6
        beq .r
        iny
.r      rts

; Pair: the lines of page `page` for two.
        SUBROUTINE
Pair    lda #SL_SAYS2
        sta ls
        sta ls+1
        sta ls+2
        lda page
        cmp #2
        beq .elem
        jsr Relation            ; six lines each, three to a page
        sty bi
        tya
        asl
        adc bi
        asl
        ldx page
        beq .three
        adc #3
.three  adc #L_REL
        ldx #0
.l      sta lw+1,x
        clc
        adc #1
        inx
        cpx #3
        bne .l
        jmp FarBack
.elem   ldy #K_STEM             ; their elements: bi yours, bj theirs
        jsr Kept
        lsr
        sta bi
        lda stem
        lsr
        sta bj
        lda bi
        asl
        asl
        adc bi
        adc bj
        adc #L_ELEMENTS
        sta lw+1
        lda bj
        sec
        sbc bi
        bcs .d
        adc #5
.d      tax                     ; how far on theirs is
        clc
        adc #L_SO
        sta lw+3
        lda #L_SAME
        cpx #0
        beq .put
        lda #L_FEEDS
        cpx #1
        beq .yours
        cpx #4
        beq .theirs
        lda #L_CHECKS
        cpx #2
        beq .yours
.theirs clc
        adc bj
        bne .put                ; always
.yours  clc
        adc bi
.put    sta lw+2
        jmp FarBack
