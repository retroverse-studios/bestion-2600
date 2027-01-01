; The kit's table of rooms. There is one.
RoomSlice  .byte SL_MENU
RoomInitLo .byte <(BeInit-1)
RoomInitHi .byte >(BeInit-1)
RoomWorkLo .byte <(BeWork-1)
RoomWorkHi .byte >(BeWork-1)
RoomKernLo .byte <(NuKernel-1)
RoomKernHi .byte >(NuKernel-1)
