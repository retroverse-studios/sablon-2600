; The kit's table of rooms: only the game.
RoomSlice  .byte SL_MENU
RoomInitLo .byte <(GaInit-1)
RoomInitHi .byte >(GaInit-1)
RoomWorkLo .byte <(GaWork-1)
RoomWorkHi .byte >(GaWork-1)
RoomKernLo .byte <(ShKernel-1)
RoomKernHi .byte >(ShKernel-1)
