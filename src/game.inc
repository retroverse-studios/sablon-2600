; game.inc: the whole game so far. The kit's room 0.
;
; Fire makes four figures of dots. Turned on their side they make four more, and
; then each pair is added, a row at a time, until one figure is left: the
; Judge. Every sum is done before anything is shown, and what is seen is
; those sums being uncovered. Fire again, while it goes on, uncovers the rest at once.

S_CLEAN = 0                     ; the RAM is being cleared. The kernel draws nothing
S_TITLE = 1
S_SAND  = 2                     ; the first four figures, a row at a time
S_TURN  = 3                     ; the next four: the same dots, read across
S_ADD   = 4                     ; the other seven
S_JUDGE = 5

MOTHERS = 4                     ; figures 0 to 3, 4 to 7 the Daughters,
CHILD   = 8                     ; and 8 to 14, each from two above it
JUDGE   = 14

        SUBROUTINE
GaInit  lda #$5A                ; when fire is pressed decides the rest
        sta rnd
        lda #$C3
        sta rnd+2
        lda #$FF
        sta shown
        sta shown+1
        lda #0
        sta moving
        sta land
        sta loud
        sta whalf
        sta qn
        lda #S_CLEAN
; falls through
Go      sta state               ; begin state A
        lda #0
        sta clock
        sta tap
        rts

        SUBROUTINE
GaWork  cmp #0
        bne .under
        lda flyx+2              ; before the picture: the sprites to their places
        ldx #0
        jsr PosObject
        lda flyx+3
        ldx #1
        jsr PosObject
        sta WSYNC
        sta HMOVE
        jsr Return              ; the HM registers are left alone for 24 cycles
        jsr Return
        sta HMCLR
        ldx #<Plain             ; the Judge's dots shine and go dim
        ldy #>Plain
        lda state
        cmp #S_JUDGE
        bne .plain
        lda clock
        and #$20
        bne .plain
        ldx #<Lit
        ldy #>Lit
.plain  stx glow
        sty glow+1
        jmp Words
.under  inc clock               ; after it: the game's thinking
        bne .go
        dec clock               ; it stops at 255
.go     jsr Stir
        jsr Sound
        lda btnNew              ; a press waits here until something looks
        and #$80
        ora tap
        sta tap
        lda btnNew
        lsr
        bcc .play
        lda state
        beq .play
        jsr Begin
.play   jsr Play
; falls through

; Words: the next half of a line of words, if there is one to draw, and time.
        SUBROUTINE
Words   lda whalf
        beq .out
        TIME_LEFT TEXT_TICKS+6
        bcc .out
        dec whalf
        ldx whalf
        ldy #0
        cpx #2
        bcs .first
        ldy #two-one
.first  lda WordRow,x
        sta trow
        lda WordCol,x
        sta tcol
        clc
        adc one,y
        sta tptr
        lda one+1,y
        adc #0
        sta tptr+1
        jmp FarStr
.out    rts
WordRow .byte 74, 74, 67, 67
WordCol .byte 12, 0, 12, 0

; Tell: put the pair of lines X of Said on the screen.
        SUBROUTINE
Tell    lda SayUp,x
        sta ink+1
        lda SayDown,x
        sta ink
        lda SayLo,x
        sta one
        clc
        adc #24
        sta two
        lda SayHi,x
        sta one+1
        adc #0
        sta two+1
        lda #4
        sta whalf
        rts

        SUBROUTINE
Play    lda moving              ; something is sliding: nothing else happens
        beq .rest
        jmp Slide
.rest   lda qn                  ; or a row is to be drawn again
        beq .free
        dec qn
        ldx qat
        inc qat
        jmp DrawRow
.free   lda land                ; what slid here has been drawn in by now
        beq .state
        jsr Hide
.state  ldx state
        lda PlayHi,x
        pha
        lda PlayLo,x
        pha
        rts
PlayLo  .byte <(Clean-1), <(Title-1), <(Sand-1), <(Turn-1), <(Add-1), <(Judged-1)
PlayHi  .byte >(Clean-1), >(Title-1), >(Sand-1), >(Turn-1), >(Add-1), >(Judged-1)

; Fresh: carry set if fire was pressed since the last time anybody asked.
Fresh   asl tap                 ; and that leaves it 0
        rts

        SUBROUTINE
Clean   ldx clock               ; 1 to 8 the RAM, 9 to 11 the forks
        cpx #9
        bcs .fork
        dex
        txa
        jmp ShWipe
.fork   cpx #12
        bcs ToTitle
        lda Times6-9,x
        tay
        ldx #0
.six    lda Forks,y
        sta line6,x
        iny
        inx
        cpx #6
        bne .six
        ldx clock
        ldy ForkAt-9,x
        ldx #2
        jmp RowOut
Times6  .byte 0, 6, 12

ToTitle ldx #SAY_TITLE
        jsr Tell
        lda #S_TITLE
        jsr Go
        ldx #$F0
; falls through
; Chart: any four figures, and all that comes of them. X is $F0 to have it all on the screen, 0 for none.
        SUBROUTINE
Chart   stx third
        lda rnd
        and #$0F
        sta figs
        lda rnd
        lsr
        lsr
        lsr
        lsr
        sta figs+1
        lda rnd+1
        and #$0F
        sta figs+2
        lda rnd+1
        lsr
        lsr
        lsr
        lsr
        sta figs+3
        ldy #0                  ; Daughter Y: row Y of each Mother in turn, down the page
.girl   ldx #0
        stx keep
.mother lda figs,x
        and RowBit,y
        cmp #1                  ; carry is set if it is not 0
        rol keep
        inx
        cpx #MOTHERS
        bne .mother
        lda keep
        sta figs+MOTHERS,y
        iny
        cpy #4
        bne .girl
        ldx #0                  ; one dot and one is two, one and two is odd: exclusive or
        ldy #0
.child  lda figs,x
        eor figs+1,x
        sta figs+CHILD,y
        inx
        inx
        iny
        cpy #JUDGE-CHILD+1
        bne .child
        ldx #JUDGE
.see    lda figs,x
        ora third
        sta figs,x
        dex
        bpl .see
        lda #0
        sta who
        sta row
; falls through
AllRows lda #0
        sta qat
        lda #16
        sta qn
        rts

        SUBROUTINE
Title   jsr Fresh
        bcs Begin
        lda clock               ; another, for somebody walking past
        cmp #240
        bcc .r
        lda #0
        sta clock
        ldx #$F0
        jmp Chart
.r      rts

        SUBROUTINE
Begin   jsr Hide
        ldx #SAY_SAND
        jsr Tell
        lda #S_SAND
        jsr Go
        ldx #0
        jmp Chart

; Skip: carry set if fire was pressed to have it over with, and it is.
        SUBROUTINE
Skip    jsr Fresh
        bcc .r
        ldx #JUDGE
.see    lda figs,x
        ora #$F0
        sta figs,x
        dex
        bpl .see
        jsr Hide
        jsr AllRows
        jsr ToJudge
        sec
.r      rts

        SUBROUTINE
Sand    jsr Skip
        bcs .r
        lda clock
        cmp #6
        bcc .r
        lda #0
        sta clock
        lda row
        cmp #4
        beq .next
        ldx who
        jsr Uncover
        inc row
        rts
.next   lda #0
        sta row
        inc who
        lda who
        cmp #MOTHERS
        bne .r
        lda #0
        sta who
        ldx #SAY_TURN
        jsr Tell
        lda #S_TURN
        jmp Go
.r      rts

; Uncover: row `row` of figure X is on the screen from now on, with a sound that says odd or even.
        SUBROUTINE
Uncover ldy row
        lda figs,x
        ora SeenBit,y
        sta figs,x
        and RowBit,y
        cmp #1                  ; carry if it is one dot
        ldy #19
        bcc .even
        ldy #12
.even   txa
        pha
        lda #8
        ldx #4
        jsr Noise
        pla
        tax
; falls through
; Again: draw row `row` of figure X's level again.
Again   lda Level,x
        asl
        asl
        adc row
        sta qat
        lda #1
        sta qn
        rts

HOLD    = 5                     ; frames the two rows lie together before they are one
PAUSE   = 60                    ; frames to read the words before anything moves

; Turn: rows `row` and the next of Daughter `who`, each from that row's Mother.
        SUBROUTINE
Turn    jsr Skip
        bcs .r
        lda clock
        cmp #PAUSE
        bcc .r
        lda land
        beq .send
.r      rts
.send   ldx #0
.both   stx third               ; sprite X: Mother row+X's row `who`
        txa
        clc
        adc row
        tax
        ldy who
        lda figs,x
        jsr Dots
        ldy who                 ; from there, on level 0,
        lda Bottom,y
        ldy Middle,x
        jsr From
        lda third               ; to Daughter `who`'s row row+X
        clc
        adc row
        tay
        lda Bottom,y
        ldx who
        ldy Middle+MOTHERS,x
        ldx third
        jsr To
        inx
        cpx #2
        bne .both
        lda #16+HOLD
        sta moving
        rts

; Add: row `row` of figure `who`, from the same row of the two above it.
        SUBROUTINE
Add     jsr Skip
        bcs .r
        lda clock
        cmp #PAUSE
        bcc .r
        lda land
        beq .send
.r      rts
.send   ldx #0
.both   stx third
        lda who                 ; its parents are twice its number less 16, and the next
        asl
        sec
        sbc #2*CHILD
        clc
        adc third
        tax
        ldy row
        lda figs,x
        jsr Dots
        lda Level,x
        jsr High
        ldy Middle,x
        jsr From
        ldx who
        lda Level,x
        jsr High
        ldy Middle,x
        ldx third
        jsr To
        inx
        cpx #2
        bne .both
        ldx who
        lda Frames-CHILD,x
        sta moving
        rts
Frames  .byte 16+HOLD, 8+HOLD, 8+HOLD, 8+HOLD, 16+HOLD, 16+HOLD, 16+HOLD

; High: the lowest line of row `row` on level A.
High    asl
        asl
        adc row
        tay
        lda Bottom,y
        rts

; Dots: sprite `third` looks like row Y of figure A.
        SUBROUTINE
Dots    and RowBit,y
        cmp #1
        lda #%11001100          ; two dots
        bcc .two
        lda #%00110000          ; one
.two    ldy third
        sta shape,y
        rts

; From: sprite `third` starts at line A, over square Y. X is kept.
From    sty keep
        ldy third
        sta flyy+2,y
        lda keep
        asl
        asl
        sec
        sbc #5                  ; a square to the left, and a wide sprite is a dot late
        sta flyx+2,y
        lda #$80
        sta flyx,y
        sta flyy,y
        rts

; To: sprite X goes to line A, over square Y. Works out what to add each frame of 16. X is kept.
        SUBROUTINE
To      sec
        sbc flyy+2,x
        sta goesy,x
        lda #0
        sbc #0
        sta goesy+2,x
        tya
        asl
        asl
        sec
        sbc #5
        sec
        sbc flyx+2,x
        sta goesx,x
        lda #0
        sbc #0
        sta goesx+2,x
        ldy #4                  ; times 256, over 16
.twice  asl goesx,x
        rol goesx+2,x
        asl goesy,x
        rol goesy+2,x
        dey
        bne .twice
        rts

; Slide: a frame of it. In 8 frames instead of 16 it goes twice as far each time.
        SUBROUTINE
Slide   jsr Skip
        bcc .on
        rts
.on     lda moving
        cmp #HOLD+1
        bcc .still
        jsr .step
        ldx who
        cpx #CHILD+1            ; the first is slow, to be followed. The next three are not
        bcc .once
        cpx #CHILD+4
        bcs .once
        jsr .step
.once   jsr FlyOut
.still  dec moving
        bne .r
        inc land
        lda state
        cmp #S_ADD
        beq .add
        ldx who                 ; two rows of Daughter `who` have come
        inx
        inx
        inx
        inx
        jsr Uncover
        inc row
        jsr Uncover
        inc row
        dec qat
        inc qn
        lda row
        cmp #4
        bne .r
        lda #0
        sta row
        inc who
        lda who
        cmp #4
        bne .r
        lda #CHILD
        sta who
        ldx #SAY_ADD
        jsr Tell
        lda #S_ADD
        jmp Go
.add    ldx who                 ; a row of figure `who`
        jsr Uncover
        inc row
        lda row
        cmp #4
        bne .r
        lda #0
        sta row
        inc who
        lda who
        cmp #JUDGE+1
        beq ToJudge
.r      rts
.step   ldx #1
.each   lda flyx,x
        clc
        adc goesx,x
        sta flyx,x
        lda flyx+2,x
        adc goesx+2,x
        sta flyx+2,x
        lda flyy,x
        clc
        adc goesy,x
        sta flyy,x
        lda flyy+2,x
        adc goesy+2,x
        sta flyy+2,x
        dex
        bpl .each
        rts

ToJudge lda figs+JUDGE
        and #$0F
        tay
        ldx JudgeSay,y
        jsr Tell
        lda #12
        ldx #12
        ldy #20
        jsr Noise
        lda #S_JUDGE
        jmp Go

        SUBROUTINE
Judged  inc clock               ; round and round, for the light
        dec clock
        jsr Fresh
        bcc .r
        jmp Begin
.r      lda clock
        cmp #128
        bcc .same
        lda #0
        sta clock
.same   rts

; Hide: no dots are sliding.
        SUBROUTINE
Hide    lda #0
        sta moving
        sta land
        sta shape
        sta shape+1
        lda shown
        bmi .r
        jmp FlyOut
.r      rts

; DrawRow: row X of the screen, 0 to 15, from what is known of its figures.
        SUBROUTINE
DrawRow lda #0
        ldy #5
.none   sta line6,y
        dey
        bpl .none
        stx keep
        txa
        and #3
        tay
        lda SeenBit,y
        ora RowBit,y
        sta t0
        lda RowBit,y
        sta third
        txa
        lsr
        lsr
        tay
        ldx LastOf,y
        lda FirstOf,y
        sta tlen
.each   lda figs,x
        and t0
        cmp #$10
        bcc .next               ; it is not there yet
        and third
        bne .one
        ldy Middle,x
        dey
        jsr .dot
        iny
        iny
        jsr .dot
        jmp .next
.one    ldy Middle,x
        jsr .dot
.next   cpx tlen
        beq .out
        dex
        bpl .each               ; always
.out    ldx keep
        ldy Bottom,x
        ldx #DOT
        jmp RowOut
.dot    sty tcol                ; light square Y. X and Y are kept
        stx trow
        lda SqBit,y
        ldx SqByte,y
        ora line6,x
        sta line6,x
        ldx trow
        ldy tcol
        rts
FirstOf .byte 0, 8, 12, 14
LastOf  .byte 7, 11, 13, 14
RowBit  .byte 8, 4, 2, 1
SeenBit .byte $80, $40, $20, $10

        SUBROUTINE
Stir    ldy #11                 ; eleven steps of a 32-bit shift register, ARCANON's
.step   lsr rnd+3
        ror rnd+2
        ror rnd+1
        ror rnd
        bcc .no
        lda rnd+3
        eor #$80
        sta rnd+3
        lda rnd+2
        eor #$20
        sta rnd+2
        lda rnd
        eor #$03
        sta rnd
.no     dey
        bne .step
        rts
