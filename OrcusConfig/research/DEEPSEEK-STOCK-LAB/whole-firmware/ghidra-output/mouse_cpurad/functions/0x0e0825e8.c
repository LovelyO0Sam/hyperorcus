
undefined4 FUN_0e0825e8(int param_1,undefined4 param_2,undefined4 param_3,int param_4)

{
  int iVar1;
  undefined4 uVar2;
  int iVar3;
  
  iVar3 = *(int *)(param_1 + 0x10);
  iVar1 = **(int **)(param_1 + 4);
  if (*(int *)(iVar3 + 0x10) << 0x1f < 0) {
    uVar2 = 0xffffff88;
  }
  else if ((((param_4 == 0) || (*(int *)(param_4 + 4) == 0)) ||
           ((*(char *)(iVar1 + 0x20) != '\0' && (*(int *)(param_4 + 8) == 0)))) ||
          ((*(char *)(iVar1 + 6) != '\0' && (*(int *)(param_4 + 0x14) == 0)))) {
    uVar2 = 0xffffffea;
  }
  else {
    *(undefined4 *)(iVar3 + 8) = param_2;
    *(undefined4 *)(iVar3 + 0xc) = param_3;
    *(int *)(iVar3 + 4) = param_4;
    *(char *)(iVar1 + 0x10) = (char)param_3;
    *(char *)(iVar1 + 0x11) = (char)((uint)param_3 >> 8);
    uVar2 = 0;
  }
  return uVar2;
}

