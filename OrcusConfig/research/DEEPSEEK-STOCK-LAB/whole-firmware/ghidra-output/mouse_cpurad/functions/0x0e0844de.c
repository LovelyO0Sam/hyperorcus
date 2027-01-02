
int FUN_0e0844de(int param_1,int param_2)

{
  int iVar1;
  uint uVar2;
  
  if (param_2 == 0) {
    iVar1 = *(int *)(param_1 + 0x10) + 0x1c;
  }
  else {
    uVar2 = FUN_0e08449c(*(undefined4 *)(param_1 + 4));
    if ((int)uVar2 < 0) {
      iVar1 = 0;
    }
    else {
      iVar1 = *(int *)(param_1 + 0x10) + (uVar2 & 0xff) * 0x24 + 0x1c;
    }
  }
  return iVar1;
}

