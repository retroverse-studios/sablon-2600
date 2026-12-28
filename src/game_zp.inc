; The program's variables, from the kit's ROOMZP. More sit in the kit's
; multiply pointers, which nothing uses in a cartridge with KIT_NO_MULTIPLY.
one     = pSL                   ; two bytes: the first line of words on the screen
two     = pSH                   ; and the second,
whalf   = pDL                   ; and how many halves of them are still to draw
keep    = pDL+1
third   = pDH

rnd     ds 4                    ; 32 bits, never 0
state   ds 1
clock   ds 1                    ; frames since the state began, up to 255
loud    ds 1                    ; the sound, dying away
ink     ds 5                    ; the colours of the lines of words, the lowest first
tap     ds 1                    ; bit 7: fire has been pressed, and nothing has answered it yet

figs    ds 15                   ; the figures. The low four bits are its rows, 1 for one dot, the top row the highest bit;
                                ; the high four say which rows are on the screen yet, in the same order
who     ds 1                    ; which figure is being made, 0 to 14
row     ds 1                    ; and which of its rows, 0 the top one
qat     ds 1                    ; rows to draw again: the next one, 0 to 15 down the screen,
qn      ds 1                    ; and how many

line6   ds 6                    ; a line of the playfield, being put together
glow    ds 2                    ; where the colours of the shield's lines are

; The two rows of dots that slide.
moving  ds 1                    ; frames left, or 0
land    ds 1                    ; not 0 when they have arrived and are waiting to be drawn in
flyx    ds 4                    ; how far across each is: two fractions, then two whole numbers of dots
flyy    ds 4                    ; and how high its lowest line is
goesx   ds 4                    ; what is added to each every frame
goesy   ds 4
shape   ds 2                    ; what each looks like
shown   ds 2                    ; which lines they were last drawn on. Over 127 is nowhere

next    ds 1                    ; the state that follows S_CLEAN
step    ds 1                    ; steps of the chart that are done, 0 to 36
paused  ds 1                    ; 0, or $80 to stay, or $40 to stay when this step is done
held    ds 1                    ; how long the stick has been held, for the chart
view    ds 1                    ; 0 the chart or the sand, 1 a large figure, $40 the page with all of the reading
wslice  ds 1                    ; the slice that FarStr's words are in
