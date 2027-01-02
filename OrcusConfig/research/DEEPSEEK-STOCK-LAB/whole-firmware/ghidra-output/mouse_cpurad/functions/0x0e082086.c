
undefined4 FUN_0e082086(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 *puVar1;
  int iVar2;
  undefined4 uVar3;
  uint *puVar4;
  int iVar5;
  
  puVar1 = (undefined4 *)FUN_0e077534(param_2,param_3,param_3,param_4,param_4);
  if (puVar1 == (undefined4 *)0x0) {
    return 0xffffffed;
  }
  FUN_0e081f92(param_1);
  if (-1 < (int)((uint)*(byte *)(param_1 + 0x70) << 0x1f)) {
    iVar5 = puVar1[1];
    puVar4 = puVar1 + 5;
    if ((-1 < (int)(*puVar4 << 0x1f)) &&
       ((iVar2 = *(int *)(iVar5 + 4), iVar2 == 0 || (param_1 == iVar2)))) {
      iVar2 = FUN_0e081d82(param_1,param_3,param_4);
      if (iVar2 == 0) {
        uVar3 = 0xffffffc3;
      }
      else {
        *puVar1 = 0;
        if (*(undefined4 **)(iVar2 + 0x10) == (undefined4 *)0x0) {
          *(undefined4 **)(iVar2 + 0xc) = puVar1;
          *(undefined4 **)(iVar2 + 0x10) = puVar1;
        }
        else {
          **(undefined4 **)(iVar2 + 0x10) = puVar1;
          *(undefined4 **)(iVar2 + 0x10) = puVar1;
        }
        *puVar4 = *puVar4 | 1;
        uVar3 = 0;
        *(int *)(iVar5 + 4) = param_1;
      }
      goto LAB_0e0820ae;
    }
  }
  uVar3 = 0xfffffff0;
LAB_0e0820ae:
  FUN_0e07d64c(param_1 + 4);
  return uVar3;
}

