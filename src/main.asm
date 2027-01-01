; BESTION for the Atari 2600: a birthday, and which of twelve beasts its Chinese year belongs to.
;
; Built on the lab kit (kit/KIT.md): a 3E cartridge of 2K ROM slices with 1K banks
; of RAM. It is all one room, game.inc in slice 0. tools/data.py makes the pictures, the
; words and the tables.

        processor 6502

SLICES          = 16            ; 32K. Each slice is 2K; the last is the kit's fixed slice
SL_MENU         = 0             ; the program
SL_PICS         = 1             ; six beasts and the opening picture, and in the next the other six and the years
SL_WORDS        = 3             ; the general words, and the middle line's letters
SL_SAYS0        = 4             ; what it says of the beasts,
SL_SAYS1        = 5             ; and of the elements and the calendar

KIT_SCANLINES   = 1             ; a picture that does not flicker
KIT_NO_MULTIPLY = 1
KIT_NO_MULSA    = 1
KIT_NO_CELLS    = 1
KIT_NO_DOTS     = 1
KIT_NO_HELP     = 1
KIT_KEEP_SELECT = 1             ; SELECT goes back to the date

        include "kit_defs.inc"
        include "names.inc"

        org ROOMZP
        include "game_zp.inc"
ZPEND
        IF ZPEND > $F4
            ECHO "the variables leave under 12 bytes for the stack"
            ERR
        ENDIF

        seg code

        org SL_MENU * $800
        rorg $F000
        include "game.inc"
        ECHO "slice 0, the program:", [$F800 - *]d, "bytes free"

        org SL_PICS * $800
        rorg $F000
        include "pics0.inc"
        ECHO "slice 1, six beasts:", [$F800 - *]d, "bytes free"

        org [SL_PICS+1] * $800
        rorg $F000
        include "pics1.inc"
        include "years.inc"
        ECHO "slice 2, six more, and the years:", [$F800 - *]d, "bytes free"

        org SL_WORDS * $800
        rorg $F000
        include "words.inc"
        ECHO "slice 3, the words:", [$F800 - *]d, "bytes free"

        org SL_SAYS0 * $800
        rorg $F000
        include "says0.inc"
        org SL_SAYS1 * $800
        rorg $F000
        include "says1.inc"

        SUBROUTINE              ; the kit's local labels start afresh
        include "kit_fixed.inc"
