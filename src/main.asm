; BESTION for the Atari 2600: a birthday, and which of twelve beasts its Chinese year belongs to.
;
; Built on the lab kit (kit/KIT.md): a 3E cartridge of 2K ROM slices with 1K banks
; of RAM. Room 0 is the title, title.inc, and room 2 is how it works, how.inc, and room 3 a QR code, qr.inc. Room 1, game.inc in slice 0, is
; all the rest, with its sums and its pages in two.inc. tools/data.py makes its pictures, its words and its tables.

        processor 6502

SLICES          = 32            ; 64K, with room to spare. Each slice is 2K; the last is the kit's fixed slice
SL_DATES        = 0             ; room 1: the program
SL_PICS         = 1             ; six beasts and the opening picture, and in the next the other six and the years
SL_WORDS        = 3             ; the general words, and the middle line's letters
SL_SAYS0        = 4             ; what it says of the beasts,
SL_SAYS1        = 5             ; and of the elements and the calendar
SL_MENU         = 6             ; room 0: the title, and its pictures after the first in slices 7 to 13
SL_HOW          = 14            ; room 2: how it works
SL_SAYS2        = 15            ; what it says of two people
SL_TWO          = 16            ; the sums and the pages, two.inc
SL_QR           = 17            ; room 3: the QR code,
SL_QRPATH       = 18            ; and where its squares are
ROOM_DATES      = 1
ROOM_HOW        = 2
ROOM_QR         = 3
RAM_KEEP        = 2             ; the RAM bank that keeps what the next birthday would write over:
K_DATES         = 6             ; yours and your friend's, day, month and year,
K_BEAST         = 6             ; your beast,
K_STEM          = 7             ; your stem,
K_OPTS          = 8             ; and $40 if the title was set for two
K_MODE          = 9             ; and while the QR code is on show, `mode` and 2, or 0 for a new player
RAM_QR          = 3             ; the bank that the QR code is shown from
W_TWO           = $FF           ; in place of a line's number: the names of two beasts
C_GOLD          = $20
HOW_BACK        = 0             ; where it goes back to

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

        org SL_DATES * $800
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

        org SL_MENU * $800
        rorg $F000
        include "title.inc"
        ECHO "slice 6, the title:", [$F800 - *]d, "bytes free"
        include "title_pics.inc"

        org SL_HOW * $800
        rorg $F000
        include "how.inc"

        org SL_SAYS2 * $800
        rorg $F000
        include "says2.inc"
        ECHO "slice 15, the words for two:", [$F800 - *]d, "bytes free"

        org SL_TWO * $800
        rorg $F000
        include "two.inc"
        ECHO "slice 16, the sums and the pages:", [$F800 - *]d, "bytes free"

        org SL_QR * $800
        include "qr.inc"
        ECHO "slice 17, the QR code:", [$F800 - *]d, "bytes free"

        org SL_QRPATH * $800
        rorg $F000
        include "qr_path.inc"

        SUBROUTINE              ; the kit's local labels start afresh
        include "kit_fixed.inc"
