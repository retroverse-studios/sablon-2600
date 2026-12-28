; read.inc: the reading. A slice of its own, called from the fixed slice by FarRead.
;
; Four places are read: PAST, the right Witness; NEXT, the left one; the Judge; and YOU, the sixteenth
; figure, which is the Judge and the first figure added. Each has a page, with its figure large and
; three lines of words, and before the last of them comes a page with the sum that made it. The last page has all twelve lines, and the answer to the question. Fire or the stick
; to the right turns a page, and the stick to the left turns one back.
; What there is to draw is drawn a piece at a time, when there is time.

place   = goesy                 ; nothing slides here either. Which place, 0 to 3
half    = goesy+1               ; the next half line to draw, or over 127 to begin a page
bigq    = goesy+2               ; rows of the large figure still to draw
sub     = goesy+3               ; which of a place's three lines
sum     = goesx                 ; 1: the page with the sum, before the fourth place

BIGDOT  = 22                    ; lines in a dot of the large figure

        SUBROUTINE
ReadWork
        asl tap
        bcs .fwd
        lda joyNew
        bpl .not
.fwd    jmp .on
.not
        asl
        bmi .back
        lda half
        bmi .begin
        jmp .draw
.begin  jmp .page
.back   lda state
        cmp #S_ALL
        beq .last
        lda place
        cmp #3
        bne .less
        lda sum                 ; the fourth, then its sum, then the third
        bne .less
        inc sum
        jmp .page
.less   lda #0
        sta sum
        dec place
        bpl .page
        inc place
        lda #S_JUDGE
        bne Leave               ; always
.last   lda #S_READ             ; from the last page to the fourth place
        bne Leave
.on     ldx #S_END              ; after the last page, what next?
        lda state
        cmp #S_ALL
        beq .leave
        lda sum
        bne .sum
        inc place
        lda place
        cmp #3
        bne .four
        inc sum
        jmp .page
.sum    dec sum
        beq .page               ; always
.four   cmp #4
        bne .page
        dec place
        ldx #S_ALL
.leave  txa
; falls through
Leave   sta next                ; to state A, by way of an empty screen
        lda #0
        sta sum
        sta state               ; S_CLEAN
        sta clock
        sta tap
        sta view
        rts

; a page begins: its colours, and all of it to draw
.page   lda #0
        sta half
        ldx state
        cpx #S_ALL
        beq .all
        lda #$0E
        sta ink
        sta ink+1
        ldx place
        lda PlaceInk,x
        sta ink+2
        lda #4
        sta bigq
        lda #6
        ldx #12
        ldy #16
        jsr Noise
        jmp .draw
.all    ldx #4
.ink    lda AllInk,x
        sta ink,x
        dex
        bpl .ink

.draw   lda state
        cmp #S_ALL
        beq .words
        lda bigq
        beq .words
        dec bigq
        jsr BigRow
.words  TIME_LEFT TEXT_TICKS+8
        bcc .r
        lda half
        ldx state
        cpx #S_ALL
        beq .two
        cmp #6
        bcs .r
        lsr
        tax
        stx sub
        lda PageRow,x
        ldx place
        bpl .got                ; always
.two    cmp #26
        bcs .r
        lsr
        tay
        asl                     ; a line every six rows
        sta t0
        tya
        asl
        asl
        adc t0
        adc #1
        pha
        tya
        ldx #$FF
        sec
.three  inx
        sbc #3
        bcs .three
        adc #3
        sta sub
        pla
.got    sta trow
        cpx #4
        beq .answer
        jsr Figure              ; its number, and so which reading
        ldy sum
        beq .which
        jsr Sum
        jmp .half
.which  jsr Which
        jmp .half
.answer jsr Answer
.half   lda half
        inc half
        lsr
        lda #0
        bcc .left
        lda tptr
        clc
        adc #12
        sta tptr
        bcc .ok
        inc tptr+1
.ok     lda #12
.left   sta tcol
        jsr FarStr
        jmp .words
.r      rts
PageRow .byte 60, 67, 74

; Figure: A is the figure in place X, 0 to 15. X is kept.
        SUBROUTINE
Figure  ldy FigAt,x
        lda figs,y
        cpx #3
        bne .r
        eor figs                ; the first figure and the Judge
.r      and #$0F
        rts
FigAt   .byte 12, 13, 14, 14

; Which: tptr and wslice for line `sub` of the reading of figure A in place X.
        SUBROUTINE
Which   cpx #2
        bne .any
        tay                     ; only eight figures can be the Judge
        lda JudgeNo,y
.any    clc
        adc PlaceAt,x
        ldy #SL_WORDS
        cmp #IN_SLICE
        bcc .first
        sbc #IN_SLICE
        iny
.first  sty wslice
        tax                     ; 72 bytes a reading
        lda #0
        ldy #$F0
.next   dex
        bmi .line
        clc
        adc #72
        bcc .next
        iny
        bne .next               ; always
.line   sty tptr+1
        ldx sub
        clc
        adc Line24,x
        sta tptr
        bcc .r
        inc tptr+1
.r      rts
Line24  .byte 0, 24, 48
PlaceAt .byte 0, 16, 32, 40

; Sum: tptr and wslice for line `sub` of the page with the sum.
        SUBROUTINE
Sum     ldx sub
        lda SumLo,x
        sta tptr
        lda SumHi,x
        sta tptr+1
        lda #SL_SAY
        sta wslice
        rts

; Answer: tptr and wslice for the answer. The two Witnesses are bad, mixed or good, and so is the Judge.
        SUBROUTINE
Answer  lda figs+12
        and #$0F
        tax
        lda figs+13
        and #$0F
        tay
        lda Good,x              ; 0, 1 or 2 each
        clc
        adc Good,y
        ldx #0
        cmp #2
        bcc .bad
        beq .mixed
        inx
.mixed  inx
.bad    stx t0
        lda figs+14
        and #$0F
        tay
        lda Good,y
        sta t0+1
        asl
        adc t0+1
        adc t0
        tax
        lda AnsLo,x
        sta tptr
        lda AnsHi,x
        sta tptr+1
        lda #SL_SAY
        sta wslice
        rts

; BigRow: row bigq of the large figure. 0 is the top one.
        SUBROUTINE
BigRow  ldx place
        jsr Figure
        ldx bigq
        and RdBit,x
        ldy #5                  ; one dot, or two
        cmp #1
        bcs .one
        ldy #11
.one    ldx #5
.six    lda BigDots,y
        sta line6,x
        dey
        dex
        bpl .six
        lda sum
        beq .alone
        lda figs+14             ; the Judge on the left and the first figure on the right, smaller
        ldy #0
        jsr .beside
        lda figs
        ldy #12
        jsr .beside
.alone  ldx bigq
        ldy BigLow,x
        ldx #BIGDOT
        jmp RowOut
.beside ldx bigq
        and RdBit,x
        beq .two
        tya
        clc
        adc #6
        tay
.two    ldx #0
.or     lda SideDots,y
        ora line6,x
        sta line6,x
        iny
        inx
        cpx #6
        bne .or
        rts
RdBit   .byte 8, 4, 2, 1
