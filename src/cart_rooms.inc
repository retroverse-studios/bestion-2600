; The kit's table of rooms: the title, the birthday and its reading, and how it works.
RoomSlice  .byte SL_MENU, SL_DATES, SL_HOW
RoomInitLo  .byte <(TiInit-1), <(BeInit-1), <(HowInit-1)
RoomInitHi  .byte >(TiInit-1), >(BeInit-1), >(HowInit-1)
RoomWorkLo  .byte <(TiWork-1), <(BeWork-1), <(HowWork-1)
RoomWorkHi  .byte >(TiWork-1), >(BeWork-1), >(HowWork-1)
RoomKernLo  .byte <(TiKernel-1), <(NuKernel-1), <(HowKernel-1)
RoomKernHi  .byte >(TiKernel-1), >(NuKernel-1), >(HowKernel-1)
