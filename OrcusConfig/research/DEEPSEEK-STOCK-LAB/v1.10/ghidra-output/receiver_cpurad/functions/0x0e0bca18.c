
void FUN_0e0bca18(undefined4 param_1)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = DAT_0e0bca24;
  iVar2 = FUN_0e0c2360();
  if (iVar2 == 0) {
    iVar2 = *(int *)(*(int *)(DAT_0e0bc9f0 + 8) + 0x7c);
    if (iVar2 == 0) {
      return;
    }
  }
  else {
    iVar2 = DAT_0e0bc9f4;
  }
  FUN_0e0c27ba(iVar2,0,param_1,uVar1);
  return;
}

