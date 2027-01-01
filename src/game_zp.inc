; The program's variables, from the kit's ROOMZP. Eight more sit in the kit's
; multiply pointers, which nothing uses in a cartridge with KIT_NO_MULTIPLY.
sptr    = pSL                   ; two bytes: what the fixed slice's copies read
dslice  = pSH                   ; and the slice they read it from
rows    = pSH+1                 ; how many rows a column copy has, less 1
bi      = pDL                   ; scratch
bj      = pDL+1
bk      = pDH
low     = pDH+1                 ; the kernel's index of a column copy's bottom row
dmend   = mb                    ; the middle line is drawn from column dm down to this one
idle    = cur                   ; turns of `frame`, 256 each, since anything was touched. The kit's cursor, which this cartridge does not have

; The colour of every row of the screen, by zone. The kernel reads it.
zc      ds 25
Z_BIG   = 0                     ; 0-17: the large picture, two rows each, top first
Z_HEAD  = 18                    ; the small line at the top
Z_MID   = 19                    ; the middle line
Z_UND   = 20                    ; the mark under it
Z_LINE  = 21                    ; 21-24: the four small lines at the bottom

state   ds 1                    ; ST_ in game.inc
field   ds 1                    ; the part of the date being changed: 0 day, 1 month, 2 year
day     ds 1                    ; the day asked for, 1-31
mon     ds 1                    ; 1-12
yr      ds 1                    ; 0-199: years since 1900
eday    ds 1                    ; the day, no later than its month's last
rep     ds 1                    ; frames the stick has been held
hold    ds 1                    ; frames fire has been held
w       ds 1                    ; frames to wait before the next step
; Drawing is done a piece at a time, when a frame has time for a piece.
dl      ds 1                    ; bit n: small line n is to draw
lhalf   ds 1                    ; 0: its left half is next
dm      ds 1                    ; columns of the middle line still to draw
du      ds 1                    ; the mark is to draw
dg      ds 1                    ; columns of the large picture still to draw, down to
dgend   ds 1                    ; this one
iris    ds 1                    ; the picture opens and closes from its middle, by colour alone: 0 shut to 9 open
irisT   ds 1                    ; where it is going
sfx     ds 2                    ; two sounds at once: a step in SfxTab each,
sfxt    ds 2                    ; and frames left of it
; The birthday's year.
beast   ds 1                    ; 0 the Rat to 11 the Pig
shown   ds 1                    ; the one on the screen, as the wheel goes round
stem    ds 1                    ; 0 to 9: the element is half of it, and odd is yin
flags   ds 1                    ; bit 0: born before that year's New Year. Bit 1: another beast, if the year began in spring
cyr     ds 1                    ; the Chinese year, less 1875
spin    ds 1                    ; how many beasts are still to go by
lastpg  = spin                  ; and after that, the last page there is
pick    = w                     ; the line of the menu, 1 to 4
page    ds 1                    ; of the reading. While the wheel is made ready: how far that has got
; What is on the screen, or soon will be.
lw      ds 5                    ; each small line's number in its slice,
ls      ds 3                    ; and for lines 1 to 3 the slice. 0 and 4 are always the general words
mc      ds 12                   ; the middle line, by MED_ORDER in tools/data.py
mode    ds 1                    ; whose it is. Bit 0: your friend's. 7: both of you are on show. 6: your friend comes after the first page
buf     ds 12                   ; half a line of words being made
; The QR code's, over the colours and the words: room 1 sets them all up again.
qec     = zc                    ; 26: the correction bytes, over `state` too; before that, the message's digits
qstep   = mc                    ; what to do next
qi      = mc+1                  ; how far it has got
qready  = mc+2                  ; 1: there is a code to show
qk      = mc+3                  ; the byte of the message
qb      = mc+4                  ; and its bits, as they go
qmask   = mc+5                  ; the dots of a byte to turn over
qv      = mc+6                  ; QR_VARS of them: the bytes that change
