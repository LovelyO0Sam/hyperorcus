
undefined4 FUN_0e082432(int param_1,int param_2)

{
  int iVar1;
  undefined4 uVar2;
  undefined4 unaff_r4;
  undefined4 unaff_r5;
  undefined4 unaff_r6;
  int iVar3;
  int iVar4;
  undefined4 unaff_lr;
  
  iVar3 = *(int *)(param_1 + 4);
  if ((*(char *)(param_2 + 0x18) < '\0') && (iVar1 = FUN_0e08175e(iVar3), iVar1 != 0)) {
    return 0xffffffff;
  }
  *(int *)(param_2 + 0x1a) = param_1;
  iVar3 = *(int *)(iVar3 + 0x18);
  iVar4 = *(int *)(iVar3 + 8);
  (**(code **)(iVar4 + 0x3c))();
  iVar1 = FUN_0e082880(*(undefined4 *)(iVar3 + 0x10));
  if ((iVar1 == 0) || (*(char *)(param_2 + 0x18) == '\0')) {
    uVar2 = 0xffffffff;
  }
  else {
    iVar1 = FUN_0e0828ba(iVar3);
    if ((iVar1 == 0) || (-1 < (int)((uint)*(byte *)(iVar1 + 0x14) << 0x1f))) {
      uVar2 = 0xffffffed;
    }
    else {
      *(byte *)(param_2 + 0x19) = *(byte *)(param_2 + 0x19) & 0xfe;
      uVar2 = (**(code **)(iVar4 + 4))
                        (iVar3,iVar1,param_2,*(code **)(iVar4 + 4),unaff_r4,unaff_r5,unaff_r6,
                         unaff_lr);
    }
  }
  (**(code **)(iVar4 + 0x40))(iVar3);
  return uVar2;
}

