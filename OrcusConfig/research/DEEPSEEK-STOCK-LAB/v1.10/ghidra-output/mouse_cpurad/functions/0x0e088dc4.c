
/* WARNING: Removing unreachable block (ram,0x0e088ec2) */
/* WARNING: Removing unreachable block (ram,0x0e088eea) */
/* WARNING: Removing unreachable block (ram,0x0e088f12) */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0e088dc4(undefined4 param_1,uint param_2)

{
  undefined2 uVar1;
  code *pcVar2;
  uint extraout_r1;
  int unaff_r10;
  code *in_r12;
  undefined4 unaff_pc;
  char in_OV;
  uint uStack00000008;
  uint uStack000000b0;
  uint uStack000000d8;
  uint uStack00000100;
  uint uStack00000128;
  uint uStack00000148;
  uint uStack00000178;
  uint in_stack_00000360;
  undefined1 in_stack_00000390;
  
  uStack00000178 = param_2 >> 0x18;
  uStack00000148 = param_2 >> 0x18;
  uStack00000128 = (uint)*(ushort *)(uRam0e088e20 + 0x34);
  uStack00000100 = param_2 >> 0x18;
  uStack000000d8 = param_2 >> 0x18;
  uRam0e088f28 = 0xe088eac;
  uStack000000b0 = param_2 >> 0x18;
  uStack00000008 = (uint)DAT_0e089250;
  pcVar2 = (code *)(in_stack_00000360 >> 0x18);
  if (in_OV != '\0') {
    *(undefined1 *)(*(ushort *)(in_stack_00000360 + 0x36) + 0x11) = in_stack_00000390;
    pcVar2 = (code *)&SUB_0000000e;
    _SUB_0000000e = 0xe;
  }
  uVar1 = SUB42(pcVar2,0);
  *(undefined2 *)pcVar2 = uVar1;
  *(undefined2 *)pcVar2 = uVar1;
  *(undefined2 *)pcVar2 = uVar1;
  *(undefined2 *)pcVar2 = uVar1;
  *(undefined2 *)pcVar2 = uVar1;
  *(undefined2 *)pcVar2 = uVar1;
  *(undefined2 *)pcVar2 = uVar1;
  *(undefined2 *)pcVar2 = uVar1;
  *(undefined2 *)pcVar2 = uVar1;
  *(undefined2 *)pcVar2 = uVar1;
  *(undefined2 *)pcVar2 = uVar1;
  *(undefined2 *)pcVar2 = uVar1;
  *(undefined2 *)pcVar2 = uVar1;
  *(undefined2 *)pcVar2 = uVar1;
  *(undefined2 *)pcVar2 = uVar1;
  *(undefined2 *)pcVar2 = uVar1;
  *(undefined2 *)pcVar2 = uVar1;
  *(undefined2 *)pcVar2 = uVar1;
  *(undefined2 *)pcVar2 = uVar1;
  *(undefined2 *)pcVar2 = uVar1;
  *(undefined2 *)pcVar2 = uVar1;
  *(undefined2 *)pcVar2 = uVar1;
  *(undefined2 *)pcVar2 = uVar1;
  *(undefined2 *)pcVar2 = uVar1;
  *(undefined2 *)pcVar2 = uVar1;
  *(undefined2 *)pcVar2 = uVar1;
  *(undefined2 *)pcVar2 = uVar1;
  *(undefined2 *)pcVar2 = uVar1;
  *(undefined2 *)pcVar2 = uVar1;
  *(undefined2 *)pcVar2 = uVar1;
  *(undefined2 *)pcVar2 = uVar1;
  *(undefined2 *)pcVar2 = uVar1;
  *(undefined2 *)pcVar2 = uVar1;
  *(undefined2 *)pcVar2 = uVar1;
  *(undefined2 *)pcVar2 = uVar1;
  *(undefined2 *)pcVar2 = uVar1;
  *(undefined2 *)pcVar2 = uVar1;
  *(undefined2 *)pcVar2 = uVar1;
  *(undefined2 *)pcVar2 = uVar1;
  *(undefined2 *)pcVar2 = uVar1;
  *(undefined2 *)pcVar2 = uVar1;
  *(undefined2 *)pcVar2 = uVar1;
  *(undefined2 *)pcVar2 = uVar1;
  *(undefined2 *)pcVar2 = uVar1;
  *(undefined2 *)pcVar2 = uVar1;
  *(undefined2 *)pcVar2 = uVar1;
  *(undefined2 *)pcVar2 = uVar1;
  *(undefined2 *)pcVar2 = uVar1;
  *(undefined2 *)pcVar2 = uVar1;
  *(undefined2 *)pcVar2 = uVar1;
  *(undefined2 *)pcVar2 = uVar1;
  *(undefined2 *)pcVar2 = uVar1;
  VectorTableLookup(pcVar2,unaff_pc,3);
  (*in_r12)((int)pcVar2 << 0x10,pcVar2,pcVar2,pcVar2);
  (*pcVar2)(extraout_r1 >> 0x18);
  (*pcVar2)();
                    /* WARNING: Could not recover jumptable at 0x0e0891d8. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (*(code *)(unaff_r10 + 0xe0891dc))(DAT_0e089318 >> 0x18,DAT_0e089318,DAT_0e0893dc);
  return;
}

