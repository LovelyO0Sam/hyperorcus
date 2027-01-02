
void FUN_2300229c(int param_1,undefined4 param_2,undefined4 param_3,int param_4)

{
  int iVar1;
  int *unaff_r4;
  undefined4 unaff_r6;
  
  *(uint *)(param_4 + 0x510) = *(uint *)(param_4 + 0x510) & 0xfffcffff;
  iVar1 = *unaff_r4 + param_1 * 0x10000;
  *(uint *)(iVar1 + 0x510) = *(uint *)(iVar1 + 0x510) | 0x20000;
  *(undefined4 *)(*unaff_r4 + 0x354) = unaff_r6;
  return;
}

