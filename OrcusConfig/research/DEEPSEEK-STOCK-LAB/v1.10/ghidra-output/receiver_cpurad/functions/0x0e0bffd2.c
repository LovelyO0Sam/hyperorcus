
undefined4 FUN_0e0bffd2(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  undefined4 uVar2;
  int iVar3;
  int iVar4;
  
  iVar3 = *(int *)(param_1 + 0x10);
  if (*(int *)(iVar3 + 0xa4) != 2) {
    return 0xffffff7a;
  }
  iVar4 = *(int *)(iVar3 + 0xa8);
  iVar1 = FUN_0e0b71d8(param_1,0x80,*(undefined2 *)(*(int *)(iVar4 + 0xc) + 6));
  if (iVar1 == 0) {
    uVar2 = 0xfffffff4;
  }
  else {
    FUN_0e0be6a4(iVar4,iVar1);
    uVar2 = 0;
    *(byte *)(iVar1 + 0x19) = *(byte *)(iVar1 + 0x19) | 2;
  }
  uVar2 = FUN_0e0bfad2(param_1,*(undefined4 *)(iVar3 + 0xa8),uVar2,param_4);
  return uVar2;
}

