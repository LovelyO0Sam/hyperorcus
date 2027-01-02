
void FUN_0e08ad08(void)

{
  int iVar1;
  int *unaff_r4;
  int unaff_r5;
  undefined4 unaff_r6;
  
  iVar1 = *unaff_r4 + unaff_r5 * 4;
  *(uint *)(iVar1 + 0x510) = *(uint *)(iVar1 + 0x510) | 0x10000;
  *(undefined4 *)(*unaff_r4 + 0x354) = unaff_r6;
  return;
}

