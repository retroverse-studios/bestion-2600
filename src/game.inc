; game.inc: the kit's room 1. It asks for a birthday, turns a wheel of beasts, and reads the one it stops at.
;
; Entering the date is NUMERON's: up and down change the day, month or year, left and right move between them, fire goes on.
; Then a beast for each year goes by, two times round and slower and slower, and the last is yours. Fire and right turn
; the pages of its reading, left turns back. tools/model.py has the same sums and words in Python.
;
; After the reading a menu asks what next. For a friend there is another birthday and another turn of the wheel, and then
; both beasts stand side by side over three pages about the two. two.inc works out the sums and the pages.
;
; The sums: YearTab says when each year's New Year was. Before it, the year is still the last one. The year's place in
; the round of 60 then gives the beast, by twelves, and the stem, by tens.
;
; The screen, 96 dots by 80 rows:
;   rows  0-4   a small line      8-17  the middle line: the date, a year or a name
;        18     the mark         20-55  the large picture
;        56-78  four small lines
; Nothing is drawn all at once: see Units.

ST_DATE = 0
ST_SHUT = 1                     ; the opening picture goes
ST_SPIN = 2
ST_READ = 3
ST_MENU = 4
OPEN    = 9
LAPS    = 24                    ; beasts that go by before yours

LINE_TICKS = TEXT_TICKS + 8     ; half a small line
MID_TICKS = 10                  ; a column of the middle line
UND_TICKS = 34                  ; the mark
BIG_TICKS = 21                  ; a column of the large picture

        SUBROUTINE
BeInit  ldy #K_MODE             ; from the title, for a birthday. From the QR code, back to the menu of the same reading
        jsr Kept
        tax
        beq AskYou
        and #$81
        sta mode
        jsr Clean
        lda #OPEN
        sta irisT
        jsr Again
ToMenu  lda #ST_MENU
        sta state
        lda #1
        sta pick
        ldx #FX_MENU
        jsr FarX
        lda #SFX_MOVE
        jmp Play0
; AskYou: for a birthday, starting from the last one given. AskFriend: for a friend's.
AskYou  ldy #K_OPTS             ; $40 if the title says that a friend comes next
        jsr Kept
        jmp .ask
AskFriend
        lda #1
.ask    sta mode
        jsr GetDate
        jsr Clean
        ldx #4
.w      txa
        clc
        adc #W_BORN
        sta lw,x
        dex
        bpl .w
        lda #W_BLANK
        sta lw+4
        lda mode
        lsr
        bcc .you
        lda #W_FRIEND
        sta lw
.you    lda #SL_WORDS
        sta ls
        sta ls+1
        sta ls+2
        lda #$1F
        sta dl
        lda #12
        sta dg
        lda #OPEN
        sta irisT
; NewDate: the day no later than its month's last, and draw.
NewDate jsr LastDay
        cmp day
        bcc .short
        lda day
.short  sta eday
        jsr DateMid
        lda #1
        sta du
AllMid  lda #12
        sta dm
        lda #0
        sta dmend
        rts

; Clean: nothing is happening, and nothing is heard. Everything from field to irisT, but the date.
        SUBROUTINE
Clean   lda #0
        ldx #irisT-field
.z      cpx #day-field
        bcc .c
        cpx #rep-field
        bcc .n
.c      sta field,x
.n      dex
        bpl .z
        sta state
        sta sfx
        sta sfx+1
        sta sfxt
        sta sfxt+1
        sta AUDV0
        sta AUDV1
        rts

; WhoseAt: Y = where the birthday being asked for is kept, and X = 0. GetDate: from there to day, mon, yr and eday.
        SUBROUTINE
WhoseAt lda mode
        lsr
        ldy #0
        bcc .w
        ldy #3
.w      ldx #0
        rts
GetDate jsr WhoseAt
.g      jsr Kept
        sta day,x
        iny
        inx
        cpx #3
        bne .g
        lda day
        sta eday
        rts

; Split: A, under 100, as tens in X and units in A.
        SUBROUTINE
Split   ldx #0
.t      cmp #10
        bcc .out
        sbc #10
        inx
        bne .t
.out    rts

; ---------------------------------------------------------------- the frame
; Called twice a frame by the kit, with A = 0 when the controls are new.
        SUBROUTINE
BeWork  cmp #0
        bne Units
        jsr Idle
        jsr Sound
        jsr Input
        jsr Colours
; Units: pieces of drawing, while there is time for one.
Units   lda dl
        beq .mid
        TIME_LEFT LINE_TICKS
        bcc .out
        jsr LineUnit
        jmp Units
.mid    lda dm
        cmp dmend
        beq .und
        TIME_LEFT MID_TICKS
        bcc .out
        jsr MidUnit
        jmp Units
.und    lda du
        beq .big
        TIME_LEFT UND_TICKS
        bcc .out
        jsr UndUnit
        jmp Units
.big    lda dg
        cmp dgend
        beq .out
        TIME_LEFT BIG_TICKS
        bcc .out
        jsr BigUnit
        jmp Units
.out    rts

; ---------------------------------------------------------------- the controls
        SUBROUTINE
Input   lda btnNew
        and #$02                ; SELECT: another birthday
        bne .ask
        lda state
        bne .not
        jmp DateInput
.not
        cmp #ST_READ
        bcs .read
        bit btnNew              ; the wheel is turning: fire stops it
        bpl .turn
        lda spin
        cmp #2
        bcc .turn
        lda #1
        sta spin
        lsr
        sta w
.turn   jmp Turn
.ask    jmp AskYou
.read   bne .menu
        bit btn                 ; fire held for a second goes back
        bmi .held
        lda #0
        sta hold
        beq .page
.held   inc hold
        lda hold
        cmp #60
        beq .ask
.page   lda page
        ldy joyNew
        bmi .on                 ; right
        bit btnNew
        bmi .fire
        bit joyNew
        bvc .r
        tax                     ; left
        beq .stop
        dec page
        jmp .turned
.fire   cmp lastpg
        bne .on
        bit mode                ; the last page: a friend next, or the menu?
        bvs .friend
        jmp ToMenu
.on     cmp lastpg
        beq .stop
        inc page
.turned ldx #FX_PAGE
        jsr FarX
.moved  lda #SFX_MOVE
        jmp Play0
.stop   lda #SFX_STOP
        jmp Play0
.friend jmp AskFriend
.menu   lda pick
        bit btnNew
        bmi .pick
        ldx joyNew
        cpx #$10
        bcc .r
        cpx #$40
        bcs .r
        cpx #$20
        bcs .down
        cmp #1
        beq .stop
        dec pick
        bne .moved              ; always
.down   cmp #4
        beq .stop
        inc pick
        bne .moved              ; always
.pick   cmp #2
        beq .friend
        bcc .phone
        cmp #4
        beq .ask
        lda #0                  ; your reading again
        sta mode
Again   jsr GetDate             ; the reading for `mode`, as it was
        ldx #FX_SUMS
        jsr FarX
        lda #SFX_MOVE
        jsr Play0
        jmp Show
.phone  lda mode                ; the QR code: room 3
        ora #2
        ldy #K_MODE
        jsr Keep
        lda #ROOM_QR
        sta nextroom
.r      rts

        SUBROUTINE
DateInput
        bit btnNew
        bpl .nofire
        ldx field
        cpx #2
        bcc .fwd
        jmp Start
.fwd    inc field
        bne .moved              ; always
.nofire lda joyNew
        asl
        bcs .right
        bmi .left
        lda joy
        and #$30                ; up or down?
        beq .none
        inc rep
        ldx rep
        cpx #1
        beq .change
        cpx #24                 ; held: again after 24 frames, then every 3
        bne .out
        ldx #21
        stx rep
        bne .change
.none   sta rep
.out    rts
.right  ldx field
        cpx #2
        bcs .out
        inc field
        bcc .moved
.left   lda field
        beq .out
        dec field
.moved  lda #1
        sta du
        lda #SFX_MOVE
        jmp Play0
.change ldx field
        and #$10                ; up?
        beq .down
        lda DateMax,x           ; up: one more, and from the last to the first
        cpx #0
        bne .m
        ldy eday
        sty day
        jsr LastDay
.m      sec
        sbc day,x
        beq .wrap
        bcc .wrap
        inc day,x
        bne .done
.wrap   lda DateMin,x
        sta day,x
        jmp .done
.down   cpx #0
        bne .d
        lda eday
        sta day
.d      lda day,x
        cmp DateMin,x
        beq .top
        dec day,x
        jmp .done
.top    lda DateMax,x
        sta day,x               ; day 31 is cut to its month's last by NewDate
.done   lda #SFX_TICK
        jsr Play0
        jmp NewDate

DateMin .byte 1, 1, 0
DateMax .byte 31, 12, 199

; ---------------------------------------------------------------- the birthday is in
        SUBROUTINE
Start   lda eday
        sta day
        jsr WhoseAt             ; keep it
.k      lda day,x
        jsr Keep
        iny
        inx
        cpx #3
        bne .k
        ldx #FX_SUMS
        jsr FarX
        lda #ST_SHUT            ; and off with the opening picture
        sta state
        lda #0
        sta page
        sta irisT
        sta hold
        ldx #4
.w      sta lw,x                ; W_BLANK
        dex
        bpl .w
        ldx #11
        lda #M_BLANK
.b      sta mc,x
        dex
        bpl .b
        jsr AllMid
        lda #1
        sta du
        lda #$1F
        sta dl
        lda #0
        sta lhalf
        lda #SFX_GO
        jmp Play0

; ---------------------------------------------------------------- the wheel
; Turn: when the wait is over, everything is drawn and the picture has stopped opening or closing, the next thing.
        SUBROUTINE
Turn    lda w
        beq .ready
        dec w
.out    rts
.ready  lda dl
        ora du
        bne .out
        lda dm
        cmp dmend
        bne .out
        lda dg
        cmp dgend
        bne .out
        lda iris
        cmp irisT
        bne .out
        lda state
        cmp #ST_SPIN
        beq .spin
        lda page
        bne .go
        inc page                ; it is shut: wipe it
        lda #12
        sta dg
        rts
.go     lda #ST_SPIN
        sta state
        lda #OPEN
        sta irisT
        lda #LAPS+1
        sta spin
.spin   lda spin
        bne .next
        jmp Land
.next   dec spin
        ldx spin
        lda Waits,x
        sta w
        lda beast               ; the beast this many years before
        sec
.b      sbc spin
.c      bpl .ok
        clc
        adc #12
        jmp .c
.ok     sta shown
        lda cyr                 ; and the year
        sec
        sbc spin
        ldx #mc+4
        jsr YearDig
        lda #8
        sta dm
        lda #4
        sta dmend
        lda #9
        sta dg
        lda #3
        sta dgend
        lda #SFX_BEAST
        jmp Play0

; Frames each beast stays, the last first. No fewer than 5, and one more goes in drawing: ten a second. Any faster and they flicker.
Waits   .byte 45, 24, 19, 16, 14, 12, 10, 9, 8, 7, 7, 6, 6, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5

; YearDig: year A, counted from 1875, as four digits from zero page X on.
        SUBROUTINE
YearDig stx bi
        cmp #125
        bcc .old
        sbc #125
        pha
        ldy #2
        lda #0
        beq .put                ; always
.old    ldy #1
        cmp #25
        bcc .older
        sbc #25
        pha
        lda #9
        bne .put                ; always
.older  adc #75
        pha
        lda #8
.put    ldx bi
        sta 1,x
        sty 0,x
        pla
        jsr Split
        stx bj
        ldx bi
        sta 3,x
        lda bj
        sta 2,x
        rts

; Land: it is yours, or your friend's.
        SUBROUTINE
Land    lda mode
        lsr
        bcc .mine
        lda #$81                ; both of you, from here on
        sta mode
        bne .show               ; always
.mine   lda beast
        ldy #K_BEAST
        jsr Keep
        lda stem
        iny
        jsr Keep
.show   lda #SFX_GONG
        jsr Play0
        lda #SFX_GONG2
        jsr Play1
; falls through
; Show: the reading, from its first page: the title, the picture and the lines.
Show    lda #ST_READ
        sta state
        lda #0
        sta page
        sta iris
        sta hold
        sta dgend
        lda #12
        sta dg
        lda beast
        sta shown
        ldx #11
        lda #M_BLANK
.b      sta mc,x
        dex
        bpl .b
        ldy beast
        lda #W_YEAR
        bit mode
        bpl .one
        ldx #FX_REL             ; the five titles come after the twelve names
        jsr FarX
        tya
        clc
        adc #12
        tay
        lda #W_TWO
.one    sta lw
        ldx NameCol,y
        lda NameAt,y
        tay
.n      lda NameCh,y
        bmi .named
        sta mc,x
        iny
        inx
        bne .n                  ; always
.named  jsr AllMid
        ldx #FX_PAGE
        jsr FarX
        lda #$1F
        sta dl
        rts

; ---------------------------------------------------------------- colour
; Every frame: the picture opens or shuts by a step, and each zone is given its colour.
        SUBROUTINE
Colours lda iris
        cmp irisT
        beq .still
        bcs .shut
        inc iris
        bcc .still
.shut   dec iris
.still  lda #C_PAPER            ; the wheel is red, as paper-cuts are
        ldx state
        cpx #ST_READ
        bcc .hue
        bit mode                ; two of you are gold,
        bmi .gold
        lda stem                ; and your beast is its element's colour
        lsr
        tax
        lda ElemInk,x
        jmp .hue
.gold   lda #C_GOLD
.hue    sta bi
        ldx #17
.z      lda NDist,x
        cmp iris
        bcs .dark
        lda state
        beq .name
        lda Grad,x
        ora bi
        bne .put                ; always
.name   lda frame               ; the opening picture: a light goes up it
        lsr
        lsr
        stx bj
        clc
        adc bj
        and #$0F
        tay
        lda Shine,y
        ora bi
        bne .put                ; always
.dark   lda #0
.put    sta zc+Z_BIG,x
        dex
        bpl .z
        lda #C_TELLS
        sta zc+Z_HEAD
        sta zc+Z_MID
        ldx #3
        ldy state
        beq .date
.l      sta zc+Z_LINE,x
        dex
        bpl .l
        ldx #C_DOES
        stx zc+Z_LINE+3
        cpy #ST_MENU
        beq .menu
        cpy #ST_READ
        bne .r
        bit mode
        bmi .r
        lda page                ; the element's own line
        beq .own
        cmp #3
        bne .r
.own    lda bi
        ora #$0C
        sta zc+Z_LINE
.r      rts
.menu   stx zc+Z_HEAD           ; the top line says how to choose
        ldx #4                  ; the line you are on is yellow
.p      lda #C_OTHER
        cpx pick
        bne .o
        lda #C_DOES
.o      sta zc+Z_LINE-1,x
        dex
        bne .p
        rts
.date   lda frame
        and #$10
        beq .m
        lda #C_DOES
.m      sta zc+Z_UND
        lda #C_DOES
.i      sta zc+Z_LINE,x
        dex
        bpl .i
        rts

Grad    .byte $06, $06, $08, $08, $0A, $0A, $0C, $0C, $0C, $0C, $0A, $0A, $0A, $08, $08, $08, $06, $06
Shine   .byte $06, $06, $06, $06, $06, $06, $06, $06, $06, $08, $0A, $0C, $0E, $0C, $0A, $08
NDist   .byte 8, 7, 6, 5, 4, 3, 2, 1, 0, 0, 1, 2, 3, 4, 5, 6, 7, 8

; ---------------------------------------------------------------- drawing, a piece at a time
; LineUnit: half of the lowest small line that dl asks for.
        SUBROUTINE
LineUnit
        ldx #0
        lda dl
.f      lsr
        bcs .got
        inx
        bne .f
.got    lda LineRow,x
        sta trow
        ldy #SL_WORDS
        cpx #0
        beq .w
        cpx #4
        beq .w
        ldy ls-1,x
.w      sty dslice
        txa
        bne .line
        lda lw
        cmp #W_TWO              ; the names of two: a half from each one's line
        bne .line
        lda #SL_SAYS2
        sta dslice
        lda lhalf
        beq .first
        lda beast
        bpl .named              ; always
.first  ldy #K_BEAST
        jsr Kept
.named  clc
        adc #L_AND
        bne .at                 ; always
.line   lda lw,x
.at
        ldy #>$F000             ; 24 bytes a line: 8 and 16
        sty tptr+1
        ldy #0
        sty bi
        asl
        rol bi
        asl
        rol bi
        asl
        rol bi
        sta tptr
        ldy bi
        sty bj
        asl
        rol bi
        clc
        adc tptr
        sta tptr
        lda bi
        adc bj
        adc tptr+1
        sta tptr+1
        lda #12
        sta tlen
        ldy lhalf
        bne .right
        sta lhalf
        sty tcol                ; 0
        txa
        bne .go
        lda lw
        cmp #W_YEAR
        beq .year
.go     jmp NuStr
.right  sta tcol
        clc
        adc tptr
        sta tptr
        bcc .nc
        inc tptr+1
.nc     lda dl
        eor Bits,x
        sta dl
        lda #0
        sta lhalf
        jmp NuStr
; The top line begins with a year. Its first half is made here.
.year   ldx #11
.y      lda YearHalf,x
        sta buf,x
        dex
        bpl .y
        lda cyr
        ldx #buf+1
        jsr YearDig
        ldx #3
.n      lda buf+1,x
        ora #"0"
        sta buf+1,x
        dex
        bpl .n
        lda #buf
        sta tptr
        lda #0
        sta tptr+1
        jmp DrawStr

LineRow .byte 0, 56, 62, 68, 74
Bits    .byte $01, $02, $04, $08, $10

; MidUnit: the next column of the middle line.
        SUBROUTINE
MidUnit dec dm
        ldx dm
        ldy mc,x
        lda MedLo,y
        sta sptr
        lda MedHi,y
        sta sptr+1
        lda #SL_WORDS
        sta dslice
        lda #9
        sta rows
        lda #79-17
        sta low
        jmp NuCol

; DateMid: the date to the middle line: 30 DEC 2026.
        SUBROUTINE
DateMid ldx #11
        lda #M_BLANK
.b      sta mc,x
        dex
        bpl .b
        lda eday
        jsr Split
        sta mc+1
        txa
        beq .mon                ; no nought before a day of one digit
        sta mc
.mon    lda mon                 ; three letters a month
        asl
        adc mon
        tay
        ldx #2
.m      lda Mon3-1,y
        sta mc+3,x
        dey
        dex
        bpl .m
        lda yr
        clc
        adc #25
        ldx #mc+7
        jmp YearDig

; UndUnit: the mark, under the part of the date being changed.
        SUBROUTINE
UndUnit lda #0
        sta du
        ldx #11
.c      stx bi
        lda #0
        ldy state
        bne .put
        ldy field
        lda UndHi,y
        cmp bi
        lda #0
        bcc .put
        txa
        cmp UndLo,y
        lda #0
        bcc .put
        lda #$FE
.put    ldy #79-18
        jsr NuPut
        ldx bi
        dex
        bpl .c
        rts

UndLo   .byte 0, 3, 7
UndHi   .byte 1, 5, 10

; BigUnit: the next column of the opening picture, of nothing, or of a beast, which has columns 3 to 8.
        SUBROUTINE
BigUnit dec dg
        lda #SL_PICS
        sta dslice
        lda #35
        sta rows
        ldx dg
        lda state
        beq .logo
        cmp #ST_SHUT
        beq .none
        bit mode
        bmi .two
        txa
        sec
        sbc #3
        bcc .none
        cmp #6
        bcs .none
        ldy shown
        bcc .pic                ; always
.two    txa                     ; yours on the left, and your friend's on the right
        ldy beast
        sec
        sbc #6
        bcs .pic
        ldy #K_BEAST
        jsr Kept
        tay
        txa
.pic    tax                     ; column X of beast Y
        cpy #6
        bcc .six
        inc dslice
.six    lda BeastLo,y
        clc
        adc Times36,x
        sta sptr
        lda BeastHi,y
        adc #0
        bne .go                 ; always
.none   lda #<Blank
        sta sptr
        lda #>Blank
        bne .go                 ; always
.logo   lda LogoLo,x
        sta sptr
        lda LogoHi,x
.go     sta sptr+1
        lda #79-55
        sta low
        ldx dg
        jmp NuCol

Times36 .byte 0, 36, 72, 108, 144, 180

        include "tables.inc"
