
undefined8
FUN_23007bfc(undefined4 param_1,undefined4 param_2,undefined4 param_3,int param_4,undefined4 param_5
            ,undefined4 param_6)

{
  uint uVar1;
  int unaff_r4;
  undefined4 unaff_r6;
  int in_stack_000003c4;
  
  uVar1 = (uint)(param_4 >> 0xb) >> 0x18;
  *(uint *)uVar1 = uVar1;
  *(undefined4 *)(uVar1 + 4) = param_3;
  *(int *)(uVar1 + 8) = param_4;
  *(int *)(uVar1 + 0xc) = unaff_r4;
  *(undefined4 *)(uVar1 + 0x10) = unaff_r6;
  *(undefined2 *)(unaff_r4 + 0x16) = 0x8354;
  return CONCAT44(in_stack_000003c4 >> 0xb,param_6);
}

