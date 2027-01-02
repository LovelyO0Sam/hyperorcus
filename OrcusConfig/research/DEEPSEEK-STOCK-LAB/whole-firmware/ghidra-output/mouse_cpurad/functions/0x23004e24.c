
undefined1 FUN_23004e24(int param_1,int param_2,undefined1 *param_3,undefined4 param_4)

{
  int iVar1;
  undefined1 uVar2;
  byte bVar3;
  int iVar4;
  int iVar5;
  
  iVar1 = DAT_23004e94;
  iVar4 = param_1 * 0x142;
  iVar5 = DAT_23004e94 + iVar4;
  if (*(char *)(iVar5 + 1) == '\0') {
    uVar2 = 0;
    if ((param_2 != 0) && (param_3 != (undefined1 *)0x0)) {
      *param_3 = *(undefined1 *)((uint)*(byte *)(iVar5 + 3) * 0xd + iVar4 + DAT_23004e94 + 10);
      thunk_FUN_0e0885fc(param_2,(short)(ushort)*(byte *)(iVar5 + 3) * 0xd + iVar4 + 0xb + iVar1,
                         *(undefined1 *)((uint)*(byte *)(iVar5 + 3) * 0xd + iVar4 + iVar1 + 10),
                         iVar4 + 0xb,param_4);
      bVar3 = *(char *)(iVar5 + 3) + 1;
      if (*(byte *)(iVar5 + 4) <= bVar3) {
        bVar3 = 0;
      }
      *(byte *)(iVar5 + 3) = bVar3;
      if (*(byte *)(iVar5 + 2) == bVar3) {
        *(undefined1 *)(iVar5 + 1) = 1;
      }
      uVar2 = 1;
      *(undefined1 *)(iVar1 + param_1 * 0x142) = 0;
    }
  }
  else {
    uVar2 = 0;
  }
  return uVar2;
}

