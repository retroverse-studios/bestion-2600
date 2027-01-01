; This cartridge's own routines in the fixed slice: what must run while the
; cartridge's RAM, or a slice of data, is in the window instead of the program.
;
;   NuKernel  the picture, with a colour for every row, in scanlines
;   NuCol     a column of a picture, from a data slice to the RAM
;   NuStr     words from a data slice to the picture
;   NuPut     one byte to the picture
;   Peek      one byte of a data slice
;   Keep, Kept  one byte of the bank that keeps things
;   FarX      two.inc's work
;   LastDay, Idle, Play0, Play1, Sound
;
; NuKernel and its copies are NUMERON's, and Many Worlds' before that.

; The zone of each row, by the kernel's index: 79 - row.
; Rows 0-5 the top line; 6-17 the middle line; 18-19 the mark; 20-55 the
; large picture; 56-79 the four small lines, six rows each.
        IF >* != >(* + 79)
            ALIGN 256
        ENDIF
ZoneOf  ds 6, Z_LINE+3
        ds 6, Z_LINE+2
        ds 6, Z_LINE+1
        ds 6, Z_LINE
.z      SET 17
        REPEAT 18
        .byte .z, .z
.z      SET .z - 1
        REPEND
        ds 2, Z_UND
        ds 12, Z_MID
        ds 6, Z_HEAD
        IF >ZoneOf != >(ZoneOf + 79)
            ECHO "ZoneOf crosses a page: the kernel's ldx would take a cycle more"
            ERR
        ENDIF

; ---------------------------------------------------------------- the picture
; The kit's scanline picture (kit/KIT.md, "Scanlines, not flicker") with a
; colour for each row, set while the beam is still left of the picture. The
; top line of a row shows the even strips and the bottom line the odd ones,
; so nothing flickers. An HMOVE at the start of the bottom line moves the
; players 8 dots right, and one at its very end, cycle 73, moves them back.
        SUBROUTINE
NuKernel
        ldy #79
NuFrom  lda #RAM_PIC
        sta $3E
        IF (<*) > $94           ; the loop must not cross a page
            jmp .go
            ALIGN 256
        ENDIF
.go     sta WSYNC
NuS     ldx ZoneOf,y            ; 4
        lda zc,x                ; 8
        sta COLUP0              ; 11
        sta.w COLUP1            ; 15
        lda COL0,y              ; 19
        sta GRP0                ; 22
        lda COL2,y              ; 26
        sta GRP1                ; 29
        ldx COL8,y              ; 33
        lda COL4,y              ; 37
        sta GRP0                ; 40
        lda COL6,y              ; 44
        sta GRP1                ; 47
        stx GRP0                ; 50
        lda COL10,y             ; 54
        sta GRP1                ; 57
        lda #$80                ; 59
        sta HMP0                ; 62
        sta HMP1                ; 65
        sta WSYNC
        sta HMOVE               ; 3
        lda COL1,y              ; 7
        sta GRP0                ; 10
        lda COL3,y              ; 14
        sta GRP1                ; 17
        ldx COL9,y              ; 21
        jsr Return              ; 33: time to pass. The stack is empty here
        bit frame               ; 36
        lda COL5,y              ; 40
        sta GRP0                ; 43
        lda COL7,y              ; 47
        sta GRP1                ; 50
        stx GRP0                ; 53
        lda COL11,y             ; 57
        sta GRP1                ; 60
        lda #0                  ; 62
        sta HMP0                ; 65
        sta HMP1                ; 68
        dey                     ; 70
        sta HMOVE               ; 73: late, so 0 is 8 dots left
        bpl NuS                 ; 76, the next line's 0
        IF >NuS != >*
            ECHO "NuKernel's loop crosses a page: the branch back would take a cycle more"
            ERR
        ENDIF
        jmp HiOff

; ---------------------------------------------------------------- copies
; NuCol: rows+1 bytes from sptr, in slice dslice, to column X (0-11) of the
; picture, bottom row first, from the kernel's index `low` up.
        SUBROUTINE
NuCol   lda ColWLo,x
        clc
        adc low
        sta wp
        lda ColWHi,x
        sta wp+1
        ldy rows
.c      ldx dslice
        stx $3F
        lda (sptr),y
        ldx #RAM_PIC
        stx $3E
        sta (wp),y
        dey
        bpl .c
NuBack  ldx curslice
        stx $3F
        rts

; NuStr: tlen characters from tptr, in slice dslice, at tcol, trow. DrawStr
; puts curslice back after every pair, so for this call curslice is dslice.
        SUBROUTINE
NuStr   lda curslice
        pha
        lda dslice
        sta curslice
        sta $3F
        jsr DrawStr
        pla
        sta curslice
        sta $3F
        rts

; NuPut: byte A to column X (0-11), kernel index Y (79 - row).
        SUBROUTINE
NuPut   pha
        lda ColWLo,x
        sta wp
        lda ColWHi,x
        sta wp+1
        lda #RAM_PIC
        sta $3E
        pla
        sta (wp),y
        jmp NuBack

; Peek: A = the byte at sptr,Y in slice dslice. Changes X.
        SUBROUTINE
Peek    ldx dslice
        stx $3F
        lda (sptr),y
        jmp NuBack

; The QR code's: what must run while its bank of RAM is in the window. SABLON's.
;   QrPut   A to the RAM at wp, and Y        QrTurn  the dots qmask of byte X, turned over
;   QrShow  the kernel, in the RAM
QrPut   ldx #RAM_QR
        stx $3E
        sta (wp),y
        jmp NuBack
QrTurn  lda #RAM_QR
        sta $3E
        lda $F000,x
        eor qmask
        sta $F000+WOFF,x
        jmp NuBack
QrShow  lda #RAM_QR
        sta $3E
        jmp $F100               ; QrKern's copy

; Keep: A to byte Y of the bank that keeps things. Kept: and back. Both keep X and Y.
        SUBROUTINE
Keep    stx low
        ldx #RAM_KEEP
        stx $3E
        sta $F400,y
        bne .b                  ; always: X is not 0
Kept    stx low
        ldx #RAM_KEEP
        stx $3E
        lda $F000,y
.b      ldx curslice
        stx $3F
        ldx low
        rts

; FarX: two.inc's, for X, and back to the program's slice. Keeps Y on the way back.
        SUBROUTINE
FarX    lda #SL_TWO
        sta curslice
        sta $3F
        jmp $F000               ; which ends with jmp FarBack, and not rts: the stack is short
FarBack lda #SL_DATES
        sta curslice
        sta $3F
        rts

; LastDay: the days in mon of yr, in A. Keeps X.
        SUBROUTINE
LastDay ldy mon
        lda MonLen-1,y
        cpy #2
        bne .out
        lda yr
        beq .feb
        and #3
        bne .feb
        lda #29
        rts
.feb    lda #28
.out    rts
MonLen  .byte 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31

; ---------------------------------------------------------------- sound
; Idle: RESET, or two minutes of nothing, goes to the title.
        SUBROUTINE
Idle    ldx #0
        lda btnNew
        lsr
        bcs .title
        lda btnNew
        ora joy
        bne .z
        lda frame
        bne .r
        inc idle
        lda idle
        cmp #28
        bne .r
.title  stx nextroom
.z      stx idle
.r      rts

; Two voices. A sound is a list of steps: tone, pitch, volume, frames. 0 frames ends it.
        SUBROUTINE
Play0   ldx #0
        beq .p
Play1   ldx #1
.p      sta sfx,x
        lda #0
        sta sfxt,x
        rts

        SUBROUTINE
Sound   ldx #1
.v      lda sfxt,x
        beq .next
        dec sfxt,x
        jmp .n
.next   ldy sfx,x
        beq .n
        lda SfxTab+3,y
        beq .stop
        sta sfxt,x
        lda SfxTab,y
        sta AUDC0,x
        lda SfxTab+1,y
        sta AUDF0,x
        lda SfxTab+2,y
        sta AUDV0,x
        tya
        clc
        adc #4
        sta sfx,x
        bne .n
.stop   sta AUDV0,x
        sta sfx,x
.n      dex
        bpl .v
        rts

SfxTab  .byte 0
SFX_HUSH  = * - SfxTab
        .byte 0, 0, 0, 0
SFX_TICK  = * - SfxTab
        .byte 4, 17, 5, 1,   0, 0, 0, 0
SFX_MOVE  = * - SfxTab
        .byte 12, 14, 6, 2,  0, 0, 0, 0
SFX_GO    = * - SfxTab
        .byte 4, 29, 6, 5,   4, 23, 6, 5,   4, 19, 6, 9,   0, 0, 0, 0
SFX_LAND  = * - SfxTab          ; the coin is in
        .byte 6, 10, 10, 2,  6, 20, 7, 3,   0, 0, 0, 0
SFX_DING  = * - SfxTab
        .byte 4, 14, 8, 4,   4, 9, 8, 6,    4, 9, 4, 6,    4, 9, 2, 8,    0, 0, 0, 0
SFX_ROAR  = * - SfxTab
        .byte 3, 20, 6, 4,   3, 15, 9, 5,   3, 17, 11, 7,  3, 21, 9, 6,   3, 26, 6, 6,   3, 31, 3, 8,   0, 0, 0, 0
SFX_BEAST = * - SfxTab          ; a beast goes by
        .byte 6, 7, 6, 1,    6, 11, 3, 1,   0, 0, 0, 0
SFX_GONG  = * - SfxTab          ; and one stays
        .byte 12, 29, 12, 5, 12, 29, 10, 7, 12, 29, 8, 9, 12, 29, 6, 12, 12, 29, 4, 16, 12, 29, 2, 22, 0, 0, 0, 0
SFX_GONG2 = * - SfxTab          ; its other note
        .byte 6, 3, 8, 4,    6, 3, 6, 6,    6, 3, 4, 9,   6, 3, 2, 14,  0, 0, 0, 0
SFX_STOP  = * - SfxTab          ; there is no way there
        .byte 6, 24, 6, 5,   0, 0, 0, 0
