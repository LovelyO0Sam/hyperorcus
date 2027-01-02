
char FUN_0e08a8f8(uint param_1,int param_2)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  uint uVar4;
  int iVar5;
  
  uVar1 = DAT_0e08aa80;
  iVar3 = DAT_0e08aa7c;
  uVar4 = param_1;
  if ((int)(param_1 << 0x18) < 0) {
    uVar4 = param_1 & 0x7f;
  }
  iVar2 = uVar4 * 0xc;
  iVar5 = DAT_0e08aa7c + iVar2;
  if (*(char *)(iVar5 + 10) != '\0') {
    *(undefined1 *)(iVar5 + 10) = 0;
    thunk_FUN_0e080306(uVar1);
    if (*(char *)(iVar5 + 1) == '\0') {
      return (*(byte *)(iVar5 + 1) ^ 1) << 2;
    }
    return '\x03';
  }
  if (param_2 == 0) {
    if (*(char *)(iVar5 + 1) == '\0') {
      if ((*(char *)(DAT_0e08aa7c + iVar2) != '\x01') && (*(char *)(DAT_0e08aa7c + iVar2) == '\0'))
      {
        FUN_0e08b108(*(undefined1 *)((uint)*DAT_0e08aa84 * 7 + uVar4 * 0x10 + DAT_0e08aa88 + 2),1,
                     uVar4,(short)(ushort)*DAT_0e08aa84 * 7 + 4 + uVar4 * 0x10 + DAT_0e08aa88);
        *(undefined1 *)(iVar5 + 1) = 1;
        *(undefined1 *)(iVar5 + 10) = 1;
        uVar1 = thunk_FUN_0e06c15c();
        FUN_0e08a578(param_1,uVar1);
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
  else if (*(char *)(DAT_0e08aa7c + iVar2) == '\0') {
    *(undefined1 *)(DAT_0e08aa7c + iVar2) = 1;
    iVar2 = thunk_FUN_0e06c150();
    if (((iVar2 == 0) ||
        ((*(byte *)(*DAT_0e08aa8c + 6) == param_1 &&
         (*(char *)((uint)*(byte *)(DAT_0e08aa90 + 4) * 0xe9 + DAT_0e08aa90 + 0x17) == '\x01')))) ||
       ((*(byte *)(*DAT_0e08aa94 + 6) == param_1 &&
        (*(char *)((uint)*(byte *)(DAT_0e08aa90 + 4) * 0xe9 + DAT_0e08aa90 + 0x18) == '\x01')))) {
      FUN_0e08b108(*(undefined1 *)((uint)*DAT_0e08aa84 * 7 + uVar4 * 0x10 + DAT_0e08aa88 + 2),0,
                   uVar4,(short)(ushort)*DAT_0e08aa84 * 7 + 4 + uVar4 * 0x10 + DAT_0e08aa88);
      iVar3 = uVar4 * 0xc + iVar3;
      *(undefined1 *)(iVar3 + 1) = 0;
      *(undefined1 *)(iVar3 + 10) = 1;
      uVar1 = thunk_FUN_0e06c168();
    }
    else {
      uVar1 = thunk_FUN_0e06c150();
    }
    FUN_0e08a578(param_1,uVar1);
  }
  else if (*(char *)(DAT_0e08aa7c + iVar2) == '\x01') {
    FUN_0e08b108(*(undefined1 *)((uint)*DAT_0e08aa84 * 7 + uVar4 * 0x10 + DAT_0e08aa88 + 2),0,uVar4,
                 (short)(ushort)*DAT_0e08aa84 * 7 + 4 + uVar4 * 0x10 + DAT_0e08aa88);
    *(undefined1 *)(iVar5 + 1) = 0;
    *(undefined1 *)(iVar5 + 10) = 1;
    uVar1 = thunk_FUN_0e06c168();
    FUN_0e08a578(param_1,uVar1);
    return '\x02';
  }
  return '\0';
}

