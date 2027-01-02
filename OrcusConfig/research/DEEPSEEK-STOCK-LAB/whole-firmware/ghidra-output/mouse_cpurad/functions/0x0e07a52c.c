
undefined4 FUN_0e07a52c(uint *param_1,undefined4 param_2,int param_3,undefined4 param_4)

{
  int iVar1;
  undefined4 uVar2;
  int iVar3;
  int iVar4;
  
  iVar1 = DAT_0e07a55c;
  iVar3 = (uint)(byte)param_1[1] * 0xc;
  iVar4 = DAT_0e07a55c + iVar3;
  if (*(char *)(iVar4 + 8) == '\0') {
    *(undefined4 *)(iVar4 + 4) = param_4;
    *(undefined1 *)(iVar4 + 8) = 1;
    *(int *)(iVar1 + iVar3) = param_3;
    if (param_3 != 0) {
      FUN_0e0757e4((*param_1 & 0x1fffff) >> 0xc);
    }
    uVar2 = DAT_0e07a560;
  }
  else {
    uVar2 = DAT_0e07a564;
  }
  return uVar2;
}

