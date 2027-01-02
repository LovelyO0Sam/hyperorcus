
void FUN_0e0ba64c(int param_1,int param_2)

{
  byte bVar1;
  int iVar2;
  int iVar3;
  int iVar4;
  
  iVar2 = FUN_0e0baaa8(param_2);
  iVar3 = FUN_0e0c1d9c();
  iVar4 = param_1 * 0xc + DAT_0e0ba6a8;
  if (iVar3 == 0xf) {
    bVar1 = *(byte *)(iVar4 + 8);
  }
  else {
    bVar1 = *(byte *)(iVar4 + 9);
  }
  if (((*(int *)(DAT_0e0ba6a8 + param_1 * 0xc + 4) != iVar2) &&
      (*(int *)(DAT_0e0ba6a8 + param_1 * 0xc) != iVar2)) && (iVar2 = FUN_0e0c1d1e(), iVar2 != 0)) {
    FUN_0e0baaa0();
  }
  if (param_2 + 0xacfd4000U < 0x1065) {
    iVar2 = 0x100;
  }
  else {
    iVar2 = 0x80;
  }
  *(uint *)(iVar2 + param_2) = bVar1 | 0x80000000;
  return;
}

