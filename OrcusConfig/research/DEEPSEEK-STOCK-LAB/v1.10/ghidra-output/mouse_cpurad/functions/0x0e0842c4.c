
undefined4 FUN_0e0842c4(int param_1,undefined4 param_2,undefined4 *param_3)

{
  uint uVar1;
  undefined4 uVar2;
  int iVar3;
  
  iVar3 = *(int *)(param_1 + 4);
  uVar1 = FUN_0e08429c(iVar3);
  if ((int)uVar1 < 0) {
    uVar2 = 0xffffffea;
  }
  else {
    uVar2 = 0;
    *param_3 = *(undefined4 *)(iVar3 + (uVar1 & 0xff) * 4);
    *(undefined2 *)(param_3 + 1) = 0;
  }
  return uVar2;
}

