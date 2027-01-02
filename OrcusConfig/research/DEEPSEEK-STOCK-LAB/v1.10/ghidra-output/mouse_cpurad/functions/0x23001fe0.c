
char FUN_23001fe0(uint param_1,int param_2)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  uint uVar4;
  int iVar5;
  
  uVar1 = DAT_23002168;
  iVar3 = DAT_23002164;
  uVar4 = param_1;
  if ((int)(param_1 << 0x18) < 0) {
    uVar4 = param_1 & 0x7f;
  }
  iVar2 = uVar4 * 0xc;
  iVar5 = DAT_23002164 + iVar2;
  if (*(char *)(iVar5 + 10) != '\0') {
    *(undefined1 *)(iVar5 + 10) = 0;
    thunk_FUN_0e08033e(uVar1);
    if (*(char *)(iVar5 + 1) == '\0') {
      return (*(byte *)(iVar5 + 1) ^ 1) << 2;
    }
    return '\x03';
  }
  if (param_2 == 0) {
    if (*(char *)(iVar5 + 1) == '\0') {
      if ((*(char *)(DAT_23002164 + iVar2) != '\x01') && (*(char *)(DAT_23002164 + iVar2) == '\0'))
      {
        FUN_230027f0(*(undefined1 *)((uint)*DAT_2300216c * 7 + uVar4 * 0x10 + DAT_23002170 + 2),1,
                     uVar4,(short)(ushort)*DAT_2300216c * 7 + 4 + uVar4 * 0x10 + DAT_23002170);
        *(undefined1 *)(iVar5 + 1) = 1;
        *(undefined1 *)(iVar5 + 10) = 1;
        uVar1 = thunk_FUN_0e06c080();
        FUN_23001c60(param_1,uVar1);
        return '\x01';
      }
    }
    else if (*(char *)(iVar5 + 1) != '\0') {
      return '\x05';
    }
  }
  else if (*(char *)(iVar5 + 1) == '\0') {
    if (*(char *)(iVar5 + 1) == '\0') {
      return '\x06';
    }
  }
  else if (*(char *)(DAT_23002164 + iVar2) == '\0') {
    *(undefined1 *)(DAT_23002164 + iVar2) = 1;
    iVar2 = thunk_FUN_0e06c074();
    if (((iVar2 == 0) ||
        ((*(byte *)(*DAT_23002174 + 6) == param_1 &&
         (*(char *)((uint)*(byte *)(DAT_23002178 + 4) * 0xe9 + DAT_23002178 + 0x17) == '\x01')))) ||
       ((*(byte *)(*DAT_2300217c + 6) == param_1 &&
        (*(char *)((uint)*(byte *)(DAT_23002178 + 4) * 0xe9 + DAT_23002178 + 0x18) == '\x01')))) {
      FUN_230027f0(*(undefined1 *)((uint)*DAT_2300216c * 7 + uVar4 * 0x10 + DAT_23002170 + 2),0,
                   uVar4,(short)(ushort)*DAT_2300216c * 7 + 4 + uVar4 * 0x10 + DAT_23002170);
      iVar3 = uVar4 * 0xc + iVar3;
      *(undefined1 *)(iVar3 + 1) = 0;
      *(undefined1 *)(iVar3 + 10) = 1;
      uVar1 = thunk_FUN_0e06c08c();
    }
    else {
      uVar1 = thunk_FUN_0e06c074();
    }
    FUN_23001c60(param_1,uVar1);
  }
  else if (*(char *)(DAT_23002164 + iVar2) == '\x01') {
    FUN_230027f0(*(undefined1 *)((uint)*DAT_2300216c * 7 + uVar4 * 0x10 + DAT_23002170 + 2),0,uVar4,
                 (short)(ushort)*DAT_2300216c * 7 + 4 + uVar4 * 0x10 + DAT_23002170);
    *(undefined1 *)(iVar5 + 1) = 0;
    *(undefined1 *)(iVar5 + 10) = 1;
    uVar1 = thunk_FUN_0e06c08c();
    FUN_23001c60(param_1,uVar1);
    return '\x02';
  }
  return '\0';
}

