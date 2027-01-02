
undefined4 FUN_0e08a738(uint param_1)

{
  char cVar1;
  undefined4 uVar2;
  int iVar3;
  int iVar4;
  uint uVar5;
  undefined8 uVar6;
  
  uVar6 = thunk_FUN_0e0802e6(DAT_0e08a8d8);
  if ((int)uVar6 == 1) {
    thunk_FUN_0e080306(DAT_0e08a8dc,1);
  }
  iVar4 = DAT_0e08a8e0;
  uVar5 = param_1;
  if ((int)(param_1 << 0x18) < 0) {
    uVar5 = param_1 & 0x7f;
  }
  iVar3 = uVar5 * 0xc;
  if (*(char *)(DAT_0e08a8e0 + iVar3 + 10) != '\0') {
    return 3;
  }
  cVar1 = *(char *)(DAT_0e08a8e0 + iVar3 + 1);
  if ((int)((ulonglong)uVar6 >> 0x20) != 0) {
    if (cVar1 == '\0') {
      return 0;
    }
    if (*(char *)(DAT_0e08a8e0 + iVar3) == '\0') {
      *(undefined1 *)(DAT_0e08a8e0 + iVar3) = 1;
      iVar3 = thunk_FUN_0e06c150();
      if (((iVar3 == 0) ||
          ((*(byte *)(*DAT_0e08a8e4 + 6) == param_1 &&
           (*(char *)((uint)*(byte *)(DAT_0e08a8e8 + 4) * 0xe9 + DAT_0e08a8e8 + 0x17) == '\x01'))))
         || ((*(byte *)(*DAT_0e08a8ec + 6) == param_1 &&
             (*(char *)((uint)*(byte *)(DAT_0e08a8e8 + 4) * 0xe9 + DAT_0e08a8e8 + 0x18) == '\x01')))
         ) {
        FUN_0e08b108(*(undefined1 *)((uint)*DAT_0e08a8f0 * 7 + uVar5 * 0x10 + DAT_0e08a8f4 + 2),0,
                     uVar5,(short)(ushort)*DAT_0e08a8f0 * 7 + 4 + uVar5 * 0x10 + DAT_0e08a8f4);
        iVar4 = uVar5 * 0xc + iVar4;
        *(undefined1 *)(iVar4 + 1) = 0;
        *(undefined1 *)(iVar4 + 10) = 1;
        uVar2 = thunk_FUN_0e06c168();
        FUN_0e08a578(param_1,uVar2);
        return 2;
      }
    }
    else if (*(char *)(DAT_0e08a8e0 + iVar3) != '\x01') {
      return 0;
    }
    uVar2 = thunk_FUN_0e06c150();
    FUN_0e08a578(param_1,uVar2);
    return 4;
  }
  if (cVar1 == '\0') {
    if (*(char *)(DAT_0e08a8e0 + iVar3) == '\x01') {
      *(undefined1 *)(DAT_0e08a8e0 + iVar3) = 0;
      iVar3 = thunk_FUN_0e06c138();
      if (((iVar3 == 0) ||
          ((*(byte *)(*DAT_0e08a8e4 + 6) == param_1 &&
           (*(char *)((uint)*(byte *)(DAT_0e08a8e8 + 4) * 0xe9 + DAT_0e08a8e8 + 0x17) == '\x01'))))
         || ((*(byte *)(*DAT_0e08a8ec + 6) == param_1 &&
             (*(char *)((uint)*(byte *)(DAT_0e08a8e8 + 4) * 0xe9 + DAT_0e08a8e8 + 0x18) == '\x01')))
         ) {
        FUN_0e08b108(*(undefined1 *)((uint)*DAT_0e08a8f0 * 7 + uVar5 * 0x10 + DAT_0e08a8f4 + 2),1,
                     uVar5,(short)(ushort)*DAT_0e08a8f0 * 7 + 4 + uVar5 * 0x10 + DAT_0e08a8f4);
        iVar4 = uVar5 * 0xc + iVar4;
        *(undefined1 *)(iVar4 + 1) = 1;
        *(undefined1 *)(iVar4 + 10) = 1;
        uVar2 = thunk_FUN_0e06c15c();
        FUN_0e08a578(param_1,uVar2);
        return 1;
      }
    }
    else if (*(char *)(DAT_0e08a8e0 + iVar3) != '\0') goto LAB_0e08a8d0;
    uVar2 = thunk_FUN_0e06c138();
    FUN_0e08a578(param_1,uVar2);
    uVar2 = 5;
  }
  else {
LAB_0e08a8d0:
    uVar2 = 0;
  }
  return uVar2;
}

