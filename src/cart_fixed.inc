; This cartridge's own routines in the fixed slice: what must run while the
; shield's RAM is in the window.
;
;   ShKernel  the picture, and the words under it, or all words
;   ShWipe    128 bytes of the shield's RAM, to nothing
;   RowOut    a line of playfield, to some lines of the RAM
;   FlyOut    the two rows of dots that slide, to the RAM
;   FarStr    half a line of words, from their slice
;   FarSand, FarRead  the marks in the sand, and the reading, each from its slice
;   Noise, Sound

; The shield's RAM: eight blocks of 128 bytes, one byte for each of 121 lines, the lowest first.
SH_PF   = $F000                 ; six: the playfield, left to right
SH_FLY  = $F300                 ; two: the sprites
LINES   = 121
DOT     = 6                     ; lines in a dot

; 128 lines, counting the one it is entered in: 2 to set up, 121 of shield, 2 dark, and 2 to give the kit its sprites back.
        SUBROUTINE
ShKernel
        lda state
        bne .go
        ldx #126                ; the RAM is not clean yet
.dark   sta WSYNC
        dex
        bne .dark
        txa
        jmp ShGive
.go     bit view
        bvc .pic
AllPage ldx #5                  ; no picture: all words
        ldy #79
        stx keep
        lda #RAM_PIC
        sta $3E
        jmp .band
.pic    lda #RAM_SHIELD
        sta $3E
        lda #5                  ; one copy, twice as wide
        sta NUSIZ0
        sta NUSIZ1
        lda #1                  ; a write to GRP1 waits until GRP0 is written
        sta VDELP1
        lda #$0E
        sta COLUP0
        sta COLUP1
        sta WSYNC
        ldy #LINES-1
        lda view
        beq .chart
        ldy #BIGLINES-1
.chart  ldx SH_FLY,y
        lda SH_FLY+$80,y
        sta GRP1
        sta WSYNC
.line   sta WSYNC
        stx GRP0                ; 3: and so both sprites
        lda (glow),y            ; 8, or 9
        sta COLUPF              ; 11
        lda SH_PF,y             ; each write lands while its part is not being drawn
        sta PF0                 ; 18
        lda SH_PF+$80,y
        sta PF1                 ; 25
        lda SH_PF+$100,y
        sta PF2                 ; 32
        lda SH_PF+$180,y
        sta PF0                 ; 39
        lda SH_PF+$200,y
        sta PF1                 ; 46
        lda SH_PF+$280,y
        sta PF2                 ; 53
        dey                     ; 55
        bmi .end                ; 57
        ldx SH_FLY,y            ; 61
        lda SH_FLY+$80,y        ; 65
        sta GRP1                ; 68
        jmp .line               ; 71, and 3 for the wait
.end    lda #0
        sta WSYNC
        sta PF0
        sta PF1
        sta PF2
        sta GRP1
        sta GRP0
        sta GRP1
        sta WSYNC
; falls through
; The kit's sprites again, and its two lines of words. A is 0. HEXON's.
ShGive  sta WSYNC
        sta COLUBK              ; 3
        sta PF0                 ; 6
        sta PF1                 ; 9
        sta PF2                 ; 12
        lda #6                  ; 14: the kit's sprites again
        sta NUSIZ0              ; 17
        sta NUSIZ1              ; 20
        lda PlaceP0             ; 24
        sta HMP0                ; 27
        bit frame               ; 30
        sta RESP0               ; 33
        nop                     ; 35
        sta RESP1               ; 38
        lda PlaceP1             ; 42
        sta HMP1                ; 45
        lda #0                  ; 47
        sta VDELP0              ; 50
        sta VDELP1              ; 53
        lda #$10                ; 55
        sta CTRLPF              ; 58
        sta WSYNC
        sta HMOVE               ; 3
        jsr Return              ; 15
        jsr Return              ; 27
        sta HMCLR               ; 30
; falls through
; The two lines of words, each in a colour of its own, from ink. It is the kit's own loop, without the cursor,
; and ESPERON's. Between the two is a blank row, and the colour changes there.
TwoLines
        lda #RAM_PIC
        sta $3E
        ldx #2
        ldy #15
        lda view
        beq AllWords
        inx                     ; under a large figure there are three lines
        ldy #22
AllWords
        stx keep
        lda #RAM_PIC
        sta $3E
        sta WSYNC
.band   lda #0                  ; the row above may have ended in letters
        sta GRP0
        sta GRP1
        dey
        dec keep
        bmi .out
        ldx keep
        lda ink,x
        sta COLUP0
        sta COLUP1
        lda BandEnd,x
        bit view
        bvc .few
        lda AllEnd,x
.few    sta third
        sta WSYNC
        sta WSYNC
.row    lda COL0,y              ; 4
        sta GRP0                ; 7
        lda COL2,y              ; 11
        sta GRP1                ; 14
        ldx COL8,y              ; 18
        jsr Return              ; 30
        bit third               ; 33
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
        nop                     ; 23
        nop                     ; 25
        lda #0                  ; 27
        sta HMP0                ; 30
        sta HMP1                ; 33
        bit third               ; 36
        lda COL5,y              ; 40
        sta GRP0                ; 43
        lda COL7,y              ; 47
        sta GRP1                ; 50
        stx GRP0                ; 53
        lda COL11,y             ; 57
        sta GRP1                ; 60
        bit third               ; 63
        nop                     ; 65
        dey                     ; 67
        cpy third               ; 70
        sta HMOVE               ; 73: late, so 0 is 8 dots left
        bne .row                ; 76, the next line's 0
        IF >.row != >*
            ECHO "the loop of the two lines of words crosses a page, at", .row
            ERR
        ENDIF
        jmp .band
.out    sta WSYNC
        jmp HiEnd
BandEnd .byte 0, 6, 13
AllEnd  .byte 0, 7, 25, 43, 61

; ShWipe: block A of RAM bank X, 0 to 7, to nothing.
        SUBROUTINE
ShWipe  stx $3E
        lsr
        tax
        lda #0
        ror
        sta wp
        txa
        ora #>[SH_PF+WOFF]
        sta wp+1
        lda #0
        ldy #127
.c      sta (wp),y
        dey
        bpl .c
; falls through
AsBack  lda curslice
        sta $3F
        rts

; RowOut: line6 to X lines of the RAM, from line Y up.
        SUBROUTINE
RowOut  lda #RAM_SHIELD
        sta $3E
.up
.n      SET 0
        REPEAT 6
        lda line6+.n
        sta SH_PF+WOFF+[.n*$80],y
.n      SET .n+1
        REPEND
        iny
        dex
        bne .up
        beq AsBack              ; always

; FlyOut: take both rows of dots off the lines they were on, and put them where they are now.
        MAC FLY                 ; sprite {1}
        ldy shown+{1}
        bmi .none
        ldx #DOT
        lda #0
.off    sta SH_FLY+WOFF+[{1}*$80],y
        iny
        dex
        bne .off
.none   ldy flyy+2+{1}
        sty shown+{1}
        ldx #DOT
        lda shape+{1}
.on     sta SH_FLY+WOFF+[{1}*$80],y
        iny
        dex
        bne .on
        ENDM
        SUBROUTINE
FlyOut  lda #RAM_SHIELD
        sta $3E
        FLY 0
        FLY 1
        jmp AsBack

; FarStr: 12 characters at tptr, in slice wslice, to column tcol and row trow.
        SUBROUTINE
FarStr  lda #12
        sta tlen
        lda curslice
        pha
        lda wslice
        jsr InSlice
        jsr DrawStr
        pla
InSlice sta curslice
        sta $3F
        rts

; FarSand: a frame of the marks in the sand, in their slice.
; FarRead: and of the reading.
FarSand lda #SL_SAND
        bne .far                ; always
FarRead lda #SL_READ
.far    jsr InSlice
        jsr $F000
        lda #SL_GAME
        beq InSlice             ; always

; The QR code's: what must run while its bank of RAM is in the window, or another slice. HEXON's.
;   QrPut   A to the RAM at wp, and Y        QrTurn  the dots qmask of byte X, turned over
;   QrShow  the kernel, in the RAM           Peek    A = the byte at sptr, and Y, of slice dslice
QrPut   ldx #RAM_QR
        stx $3E
        sta (wp),y
        jmp AsBack
QrTurn  lda #RAM_QR
        sta $3E
        lda $F000,x
        eor qmask
        sta $F000+WOFF,x
        jmp AsBack
QrShow  lda #RAM_QR
        sta $3E
        jmp $F100               ; QrKern's copy
Peek    ldx dslice
        stx $3F
        lda (sptr),y
        ldx curslice
        stx $3F
        rts

        SUBROUTINE
Noise   sta loud                ; A how loud, X what kind, Y how high
        stx AUDC0
        sty AUDF0
        rts
        SUBROUTINE
Sound   lda loud
        beq .off
        lda frame
        and #1
        bne .off
        dec loud
.off    lda loud
        sta AUDV0
        rts

        include "colours.inc"
