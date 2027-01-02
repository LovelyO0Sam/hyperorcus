
undefined4 FUN_0e0820f2(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 *puVar1;
  int iVar2;
  undefined4 uVar3;
  uint *puVar4;
  int iVar5;
  
  puVar1 = (undefined4 *)FUN_0e07755c(param_2,param_3,param_3,param_4,param_4);
  if (puVar1 == (undefined4 *)0x0) {
    return 0xffffffed;
  }
  FUN_0e081ffe(param_1);
  if (-1 < (int)((uint)*(byte *)(param_1 + 0x70) << 0x1f)) {
    iVar5 = puVar1[1];
    puVar4 = puVar1 + 5;
    if ((-1 < (int)(*puVar4 << 0x1f)) &&
       ((iVar2 = *(int *)(iVar5 + 4), iVar2 == 0 || (param_1 == iVar2)))) {
      iVar2 = FUN_0e081dee(param_1,param_3,param_4);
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
      goto LAB_0e08211a;
    }
  }
  uVar3 = 0xfffffff0;
LAB_0e08211a:
  FUN_0e07d684(param_1 + 4);
  return uVar3;
}

