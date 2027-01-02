
void FUN_0e06c1d8(void)

{
  sbyte sVar1;
  ushort uVar2;
  ushort uVar3;
  ushort uVar4;
  ushort uVar5;
  ushort uVar6;
  ushort uVar7;
  int iVar8;
  ushort *puVar9;
  undefined4 *puVar10;
  ushort *puVar11;
  undefined4 in_r3;
  
  FUN_0e06c0d8();
  FUN_0e06c174();
  *DAT_0e06c2a0 = 0;
  iVar8 = DAT_0e06c2ac;
  FUN_0e0885fc(DAT_0e06c2a8,(uint)*(byte *)(DAT_0e06c2a4 + 4) * 0xe9 + DAT_0e06c2a4 + 0x6f,0x80,
               (uint)*(byte *)(DAT_0e06c2a4 + 4),in_r3);
  puVar9 = DAT_0e06c2b4;
  *DAT_0e06c2b0 = 3;
  puVar11 = DAT_0e06c2bc;
  puVar10 = DAT_0e06c2b8;
  *DAT_0e06c2b8 = 0;
  *(undefined1 *)(puVar10 + 1) = 0;
  FUN_0e06c108();
  uVar3 = (ushort)(1 << (*(byte *)(iVar8 + 0x14) & 0x7f));
  uVar7 = (ushort)(1 << (*(byte *)(iVar8 + 0x1b) & 0x7f));
  uVar4 = uVar3 | uVar7;
  uVar6 = (ushort)(1 << *(sbyte *)(iVar8 + 0x29));
  *puVar9 = *puVar9 | uVar6 | uVar4;
  puVar9 = DAT_0e06c2c4;
  uVar2 = *puVar11;
  uVar5 = (ushort)(1 << *(sbyte *)(iVar8 + 0x30));
  *DAT_0e06c2c0 = uVar3 | *DAT_0e06c2c0 | uVar5 | uVar6;
  sVar1 = *(sbyte *)(iVar8 + 0x37);
  uVar3 = *puVar9;
  *puVar11 = uVar4 | uVar2 | uVar5;
  *puVar9 = uVar7 | uVar3 | uVar6 | (ushort)(1 << sVar1);
  return;
}

