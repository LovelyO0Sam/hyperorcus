
/* WARNING: Removing unreachable block (ram,0x0e088ec2) */
/* WARNING: Removing unreachable block (ram,0x0e088eea) */
/* WARNING: Removing unreachable block (ram,0x0e088f12) */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* WARNING: Restarted to delay deadcode elimination for space: stack */

void FUN_0e088a84(undefined4 param_1,uint param_2)

{
  ushort uVar1;
  ushort uVar2;
  undefined1 uVar3;
  undefined1 uVar4;
  undefined2 uVar5;
  code *pcVar6;
  uint extraout_r1;
  uint uVar7;
  int iVar8;
  int unaff_r6;
  int unaff_r10;
  code *in_r12;
  undefined4 unaff_pc;
  char in_OV;
  uint uStack00000010;
  int in_stack_00000030;
  uint uStack00000050;
  uint uStack00000078;
  uint uStack00000090;
  uint uStack000000c0;
  uint in_stack_000001a0;
  uint in_stack_000001b8;
  uint in_stack_000001ec;
  undefined4 uStack_8;
  uint uStack_4;
  
  uVar3 = (undefined1)(param_2 >> 0x18);
  uVar1 = *(ushort *)(unaff_r6 + 0x34);
  uVar4 = (undefined1)*(undefined2 *)(unaff_r6 + 0x34);
  NMI = uVar3;
  *(undefined1 *)(param_2 + 9) = uVar4;
  *(undefined1 *)((param_2 >> 0x18) + 10) = uVar3;
  *(undefined1 *)(uVar1 + 10) = uVar4;
  uVar2 = *(ushort *)(param_2 + 0x34);
  uRam0e088cf7 = uVar3;
  if (param_2 >> 0x18 != 0) {
    register0x00000054 = (BADSPACEBASE *)&uStack_8;
    uStack_8 = 0;
    in_stack_000001ec = (uint)*(ushort *)(in_stack_00000030 + 0x34);
    *(undefined1 *)(uRam0e088ec4 + 4) = 0x90;
    in_stack_000001a0 = (uint)uVar2;
    in_stack_000001b8 = param_2;
    uStack_4 = (uint)uVar1;
  }
  *(undefined4 *)((int)register0x00000054 + 0x2f4) = 0;
  *(uint *)((int)register0x00000054 + 0x340) = param_2 >> 0x18;
  *(undefined1 *)(param_2 + 5) = uVar3;
  *(uint *)((int)register0x00000054 + 0x1c0) = param_2;
  *(undefined4 *)((int)register0x00000054 + 0x2f4) = 0;
  *(uint *)((int)register0x00000054 + 0x318) = param_2 >> 0x18;
  uRam00000005 = 0x40;
  *(uint *)((int)register0x00000054 + 0x1c0) = param_2;
  *(undefined4 *)((int)register0x00000054 + 0x2f4) = 0;
  *(uint *)((int)register0x00000054 + 0x2f0) = (uint)uRam0e088d20;
  *(undefined1 *)(uRam0e088f74 + 6) = uVar3;
  *(uint *)((int)register0x00000054 + 0x1c0) = param_2;
  *(undefined4 *)((int)register0x00000054 + 0x2f4) = 0;
  *(uint *)((int)register0x00000054 + 0x2c8) = param_2 >> 0x18;
  uRam0e088ff7 = 0xf0;
  *(uint *)((int)register0x00000054 + 0x2a0) = param_2 >> 0x18;
  HardFault = (undefined1)*(undefined4 *)((int)register0x00000054 + 0x230);
  *(uint *)((int)register0x00000054 + 0x278) = (uint)_DAT_00000044;
  *(undefined1 *)(uRam0e088d20 + 0xd) = 0xe;
  uVar7 = (uint)_DAT_00000044;
  *(undefined4 *)((int)register0x00000054 + 0x250) = 0xe;
  Reserved1 = (undefined1)*(undefined4 *)((int)register0x00000054 + 0x270);
  *(undefined4 *)((int)register0x00000054 + 0x228) = 0xe;
  _SUB_0000000e = CONCAT11(SUB_0000000e_1,0xe);
  *(undefined4 *)((int)register0x00000054 + 0x200) = 0xe;
  uRam0e088f03 = (undefined1)*(undefined4 *)((int)register0x00000054 + 0x2b0);
  *(uint *)((int)register0x00000054 + 0x1d8) = (uint)uRam0e088e12;
  *(undefined1 *)(*(int *)((int)register0x00000054 + 0x2d0) + 0x10) = 0xe;
  *(undefined4 *)((int)register0x00000054 + 0x34) = 0;
  *(undefined4 *)((int)register0x00000054 + 0x1c0) = 0xe;
  iVar8 = *(int *)((int)register0x00000054 + 0x170);
  *(uint *)((int)register0x00000054 + 0x260) = uVar7;
  if (in_OV != '\0') {
    *(undefined4 *)((int)register0x00000054 + 0x198) = 0xe;
    uRam0e088e16 = 0xe;
    *(undefined4 *)((int)register0x00000054 + 0x2f0) = 0xe088e04;
    *(undefined4 *)((int)register0x00000054 + 0x178) = 0xe;
    *(undefined4 *)((int)register0x00000054 + 0x250) = 0xe088e04;
    *(undefined4 *)((int)register0x00000054 + 0x148) = 0xe;
    *(undefined4 *)((int)register0x00000054 + 0x2a0) = 0xe088e04;
    *(uint *)((int)register0x00000054 + 0x128) = (uint)*(ushort *)(uRam0e088e20 + 0x34);
    iVar8 = 0xe088eac;
  }
  *(undefined4 *)((int)register0x00000054 + 0x2a0) = 0xe088e04;
  *(undefined4 *)((int)register0x00000054 + 0x100) = 0xe;
  *(int *)(iVar8 + 0x7c) = iVar8;
  *(undefined4 *)((int)register0x00000054 + 0xd8) = 0xe;
  *(undefined4 *)((int)register0x00000054 + 0xb0) = 0xe;
  uVar7 = *(uint *)((int)register0x00000054 + 0x360);
  *(uint *)((int)register0x00000054 + 0x160) = uVar7;
  *(uint *)((int)register0x00000054 + 8) = (uint)DAT_0e089250;
  *(uint *)((int)register0x00000054 + 0x340) = uVar7;
  pcVar6 = (code *)(uVar7 >> 0x18);
  if (in_OV != '\0') {
    *(char *)(*(ushort *)(uVar7 + 0x36) + 0x11) =
         (char)*(undefined4 *)((int)register0x00000054 + 0x390);
    *(undefined4 *)((int)register0x00000054 + 0x360) = 0xe08910c;
    *(undefined4 *)((int)register0x00000054 + 0x3f4) = DAT_0e089218;
    pcVar6 = (code *)&SUB_0000000e;
    _SUB_0000000e = 0xe;
  }
  uVar5 = SUB42(pcVar6,0);
  *(undefined2 *)pcVar6 = uVar5;
  *(undefined2 *)pcVar6 = uVar5;
  *(undefined2 *)pcVar6 = uVar5;
  *(undefined2 *)pcVar6 = uVar5;
  *(undefined2 *)pcVar6 = uVar5;
  *(undefined2 *)pcVar6 = uVar5;
  *(undefined2 *)pcVar6 = uVar5;
  *(undefined2 *)pcVar6 = uVar5;
  *(undefined2 *)pcVar6 = uVar5;
  *(undefined2 *)pcVar6 = uVar5;
  *(undefined2 *)pcVar6 = uVar5;
  *(undefined2 *)pcVar6 = uVar5;
  *(undefined2 *)pcVar6 = uVar5;
  *(undefined2 *)pcVar6 = uVar5;
  *(undefined2 *)pcVar6 = uVar5;
  *(undefined2 *)pcVar6 = uVar5;
  *(undefined2 *)pcVar6 = uVar5;
  *(undefined2 *)pcVar6 = uVar5;
  *(undefined2 *)pcVar6 = uVar5;
  *(undefined2 *)pcVar6 = uVar5;
  *(undefined2 *)pcVar6 = uVar5;
  *(undefined2 *)pcVar6 = uVar5;
  *(undefined2 *)pcVar6 = uVar5;
  *(undefined2 *)pcVar6 = uVar5;
  *(undefined2 *)pcVar6 = uVar5;
  *(undefined2 *)pcVar6 = uVar5;
  *(undefined2 *)pcVar6 = uVar5;
  *(undefined2 *)pcVar6 = uVar5;
  *(undefined2 *)pcVar6 = uVar5;
  *(undefined2 *)pcVar6 = uVar5;
  *(undefined2 *)pcVar6 = uVar5;
  *(undefined2 *)pcVar6 = uVar5;
  *(undefined2 *)pcVar6 = uVar5;
  *(undefined2 *)pcVar6 = uVar5;
  *(undefined2 *)pcVar6 = uVar5;
  *(undefined2 *)pcVar6 = uVar5;
  *(undefined2 *)pcVar6 = uVar5;
  *(undefined2 *)pcVar6 = uVar5;
  *(undefined2 *)pcVar6 = uVar5;
  *(undefined2 *)pcVar6 = uVar5;
  *(undefined2 *)pcVar6 = uVar5;
  *(undefined2 *)pcVar6 = uVar5;
  *(undefined2 *)pcVar6 = uVar5;
  *(undefined2 *)pcVar6 = uVar5;
  *(undefined2 *)pcVar6 = uVar5;
  *(undefined2 *)pcVar6 = uVar5;
  *(undefined2 *)pcVar6 = uVar5;
  *(undefined2 *)pcVar6 = uVar5;
  *(undefined2 *)pcVar6 = uVar5;
  *(undefined2 *)pcVar6 = uVar5;
  *(undefined2 *)pcVar6 = uVar5;
  *(undefined2 *)pcVar6 = uVar5;
  VectorTableLookup(pcVar6,unaff_pc,3);
  uStack00000010 = param_2;
  uStack00000050 = param_2;
  uStack00000078 = param_2;
  uStack00000090 = param_2;
  uStack000000c0 = param_2;
  (*in_r12)((int)pcVar6 << 0x10,pcVar6,pcVar6,pcVar6);
  (*pcVar6)(extraout_r1 >> 0x18);
  *(undefined4 *)((int)register0x00000054 + 0x294) = 0;
  (*pcVar6)();
  *(undefined4 *)((int)register0x00000054 + 0x2b4) = 0;
                    /* WARNING: Could not recover jumptable at 0x0e0891d8. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (*(code *)(unaff_r10 + 0xe0891dc))(DAT_0e089318 >> 0x18,DAT_0e089318,DAT_0e0893dc);
  return;
}

