
/* WARNING: Removing unreachable block (ram,0x0e088ec2) */
/* WARNING: Removing unreachable block (ram,0x0e088eea) */
/* WARNING: Removing unreachable block (ram,0x0e088f12) */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* WARNING: Restarted to delay deadcode elimination for space: stack */

void FUN_0e088a0e(undefined4 param_1,uint param_2)

{
  ushort uVar1;
  undefined1 uVar2;
  undefined1 uVar3;
  undefined2 uVar4;
  code *pcVar5;
  uint extraout_r1;
  undefined4 uVar6;
  int iVar7;
  uint uVar8;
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
  
  uVar6 = *(undefined4 *)(iRam0e088c58 + 0x10);
  iVar7 = *(int *)(iRam0e088c58 + 0x14);
  *(char *)(*(int *)(iRam0e088c58 + 8) + 0x12) = (char)param_2;
  *(undefined4 *)(param_2 + 0x6c) = uVar6;
  uVar2 = (undefined1)(param_2 >> 0x18);
  uVar8 = (uint)*(ushort *)(iVar7 + 0x34);
  uVar3 = (undefined1)*(undefined2 *)(iVar7 + 0x34);
  NMI = uVar2;
  *(undefined1 *)(param_2 + 9) = uVar3;
  *(undefined1 *)((param_2 >> 0x18) + 10) = uVar2;
  *(undefined1 *)(uVar8 + 10) = uVar3;
  uVar1 = *(ushort *)(param_2 + 0x34);
  uRam0e088cf7 = uVar2;
  if (param_2 >> 0x18 != 0) {
    register0x00000054 = (BADSPACEBASE *)&uStack_8;
    uStack_8 = 0;
    in_stack_000001ec = (uint)*(ushort *)(in_stack_00000030 + 0x34);
    *(undefined1 *)(uRam0e088ec4 + 4) = 0x90;
    in_stack_000001a0 = (uint)uVar1;
    in_stack_000001b8 = param_2;
    uStack_4 = uVar8;
  }
  *(undefined4 *)((int)register0x00000054 + 0x2f4) = 0;
  *(uint *)((int)register0x00000054 + 0x340) = param_2 >> 0x18;
  *(undefined1 *)(param_2 + 5) = uVar2;
  *(uint *)((int)register0x00000054 + 0x1c0) = param_2;
  *(undefined4 *)((int)register0x00000054 + 0x2f4) = 0;
  *(uint *)((int)register0x00000054 + 0x318) = param_2 >> 0x18;
  uRam00000005 = 0x40;
  *(uint *)((int)register0x00000054 + 0x1c0) = param_2;
  *(undefined4 *)((int)register0x00000054 + 0x2f4) = 0;
  *(uint *)((int)register0x00000054 + 0x2f0) = (uint)uRam0e088d20;
  *(undefined1 *)(uRam0e088f74 + 6) = uVar2;
  *(uint *)((int)register0x00000054 + 0x1c0) = param_2;
  *(undefined4 *)((int)register0x00000054 + 0x2f4) = 0;
  *(uint *)((int)register0x00000054 + 0x2c8) = param_2 >> 0x18;
  uRam0e088ff7 = 0xf0;
  *(uint *)((int)register0x00000054 + 0x2a0) = param_2 >> 0x18;
  HardFault = (undefined1)*(undefined4 *)((int)register0x00000054 + 0x230);
  *(uint *)((int)register0x00000054 + 0x278) = (uint)_DAT_00000044;
  *(undefined1 *)(uRam0e088d20 + 0xd) = 0xe;
  uVar8 = (uint)_DAT_00000044;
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
  iVar7 = *(int *)((int)register0x00000054 + 0x170);
  *(uint *)((int)register0x00000054 + 0x260) = uVar8;
  if (in_OV != '\0') {
    *(undefined4 *)((int)register0x00000054 + 0x198) = 0xe;
    uRam0e088e16 = 0xe;
    *(undefined4 *)((int)register0x00000054 + 0x2f0) = 0xe088e04;
    *(undefined4 *)((int)register0x00000054 + 0x178) = 0xe;
    *(undefined4 *)((int)register0x00000054 + 0x250) = 0xe088e04;
    *(undefined4 *)((int)register0x00000054 + 0x148) = 0xe;
    *(undefined4 *)((int)register0x00000054 + 0x2a0) = 0xe088e04;
    *(uint *)((int)register0x00000054 + 0x128) = (uint)*(ushort *)(uRam0e088e20 + 0x34);
    iVar7 = 0xe088eac;
  }
  *(undefined4 *)((int)register0x00000054 + 0x2a0) = 0xe088e04;
  *(undefined4 *)((int)register0x00000054 + 0x100) = 0xe;
  *(int *)(iVar7 + 0x7c) = iVar7;
  *(undefined4 *)((int)register0x00000054 + 0xd8) = 0xe;
  *(undefined4 *)((int)register0x00000054 + 0xb0) = 0xe;
  uVar8 = *(uint *)((int)register0x00000054 + 0x360);
  *(uint *)((int)register0x00000054 + 0x160) = uVar8;
  *(uint *)((int)register0x00000054 + 8) = (uint)DAT_0e089250;
  *(uint *)((int)register0x00000054 + 0x340) = uVar8;
  pcVar5 = (code *)(uVar8 >> 0x18);
  if (in_OV != '\0') {
    *(char *)(*(ushort *)(uVar8 + 0x36) + 0x11) =
         (char)*(undefined4 *)((int)register0x00000054 + 0x390);
    *(undefined4 *)((int)register0x00000054 + 0x360) = 0xe08910c;
    *(undefined4 *)((int)register0x00000054 + 0x3f4) = DAT_0e089218;
    pcVar5 = (code *)&SUB_0000000e;
    _SUB_0000000e = 0xe;
  }
  uVar4 = SUB42(pcVar5,0);
  *(undefined2 *)pcVar5 = uVar4;
  *(undefined2 *)pcVar5 = uVar4;
  *(undefined2 *)pcVar5 = uVar4;
  *(undefined2 *)pcVar5 = uVar4;
  *(undefined2 *)pcVar5 = uVar4;
  *(undefined2 *)pcVar5 = uVar4;
  *(undefined2 *)pcVar5 = uVar4;
  *(undefined2 *)pcVar5 = uVar4;
  *(undefined2 *)pcVar5 = uVar4;
  *(undefined2 *)pcVar5 = uVar4;
  *(undefined2 *)pcVar5 = uVar4;
  *(undefined2 *)pcVar5 = uVar4;
  *(undefined2 *)pcVar5 = uVar4;
  *(undefined2 *)pcVar5 = uVar4;
  *(undefined2 *)pcVar5 = uVar4;
  *(undefined2 *)pcVar5 = uVar4;
  *(undefined2 *)pcVar5 = uVar4;
  *(undefined2 *)pcVar5 = uVar4;
  *(undefined2 *)pcVar5 = uVar4;
  *(undefined2 *)pcVar5 = uVar4;
  *(undefined2 *)pcVar5 = uVar4;
  *(undefined2 *)pcVar5 = uVar4;
  *(undefined2 *)pcVar5 = uVar4;
  *(undefined2 *)pcVar5 = uVar4;
  *(undefined2 *)pcVar5 = uVar4;
  *(undefined2 *)pcVar5 = uVar4;
  *(undefined2 *)pcVar5 = uVar4;
  *(undefined2 *)pcVar5 = uVar4;
  *(undefined2 *)pcVar5 = uVar4;
  *(undefined2 *)pcVar5 = uVar4;
  *(undefined2 *)pcVar5 = uVar4;
  *(undefined2 *)pcVar5 = uVar4;
  *(undefined2 *)pcVar5 = uVar4;
  *(undefined2 *)pcVar5 = uVar4;
  *(undefined2 *)pcVar5 = uVar4;
  *(undefined2 *)pcVar5 = uVar4;
  *(undefined2 *)pcVar5 = uVar4;
  *(undefined2 *)pcVar5 = uVar4;
  *(undefined2 *)pcVar5 = uVar4;
  *(undefined2 *)pcVar5 = uVar4;
  *(undefined2 *)pcVar5 = uVar4;
  *(undefined2 *)pcVar5 = uVar4;
  *(undefined2 *)pcVar5 = uVar4;
  *(undefined2 *)pcVar5 = uVar4;
  *(undefined2 *)pcVar5 = uVar4;
  *(undefined2 *)pcVar5 = uVar4;
  *(undefined2 *)pcVar5 = uVar4;
  *(undefined2 *)pcVar5 = uVar4;
  *(undefined2 *)pcVar5 = uVar4;
  *(undefined2 *)pcVar5 = uVar4;
  *(undefined2 *)pcVar5 = uVar4;
  *(undefined2 *)pcVar5 = uVar4;
  VectorTableLookup(pcVar5,unaff_pc,3);
  uStack00000010 = param_2;
  uStack00000050 = param_2;
  uStack00000078 = param_2;
  uStack00000090 = param_2;
  uStack000000c0 = param_2;
  (*in_r12)((int)pcVar5 << 0x10,pcVar5,pcVar5,pcVar5);
  (*pcVar5)(extraout_r1 >> 0x18);
  *(undefined4 *)((int)register0x00000054 + 0x294) = 0;
  (*pcVar5)();
  *(undefined4 *)((int)register0x00000054 + 0x2b4) = 0;
                    /* WARNING: Could not recover jumptable at 0x0e0891d8. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (*(code *)(unaff_r10 + 0xe0891dc))(DAT_0e089318 >> 0x18,DAT_0e089318,DAT_0e0893dc);
  return;
}

