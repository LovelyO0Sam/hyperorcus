
undefined4 FUN_0e08d6d0(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  undefined4 uVar2;
  byte bVar3;
  int iVar4;
  int iVar5;
  
  iVar1 = DAT_0e08d720;
  iVar5 = DAT_0e08d720 + param_1 * 0x12a;
  if (*(char *)(iVar5 + 1) == '\0') {
    iVar4 = param_1 * 0x12a + 10;
    thunk_FUN_0e088668(param_2,(short)(ushort)*(byte *)(iVar5 + 3) * 0xc + iVar4 + DAT_0e08d720,
                       param_3,iVar4,param_4);
    bVar3 = *(char *)(iVar5 + 3) + 1;
    if (*(byte *)(iVar5 + 4) <= bVar3) {
      bVar3 = 0;
    }
    *(byte *)(iVar5 + 3) = bVar3;
    if (*(byte *)(iVar5 + 2) == bVar3) {
      *(undefined1 *)(iVar5 + 1) = 1;
    }
    uVar2 = 1;
    *(undefined1 *)(iVar1 + param_1 * 0x12a) = 0;
  }
  else {
    uVar2 = 0;
  }
  return uVar2;
}

