
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined8
FUN_230079ee(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,undefined4 param_5
            ,undefined4 param_6)

{
  int unaff_r4;
  undefined2 unaff_r5;
  undefined4 unaff_r6;
  int in_stack_000003c4;
  
  *(undefined2 *)(param_1 * 0x10000000 + 8) = unaff_r5;
  _MasterStackPointer = 0;
  _NMI = 0;
  _Reset = param_3;
  _HardFault = unaff_r4;
  _MemManage = unaff_r6;
  *(undefined2 *)(unaff_r4 + 0x16) = 0x8354;
  return CONCAT44(in_stack_000003c4 >> 0xb,param_6);
}

