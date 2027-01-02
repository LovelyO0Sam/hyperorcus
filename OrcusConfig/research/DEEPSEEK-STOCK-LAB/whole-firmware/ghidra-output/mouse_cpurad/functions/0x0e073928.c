
void FUN_0e073928(void)

{
  short *psVar1;
  undefined2 *puVar2;
  undefined1 uVar3;
  uint uVar4;
  undefined4 *puVar5;
  undefined4 *puVar6;
  undefined4 *puVar8;
  undefined4 *puVar7;
  undefined4 in_r3;
  int iVar9;
  short *psVar10;
  undefined1 *puVar11;
  
  psVar1 = DAT_0e073a1c;
  FUN_0e0737b8();
  FUN_0e07359c(0x1a6000,psVar1,0x50);
  if ((*psVar1 != 0x50) ||
     (uVar4 = FUN_0e08059e(psVar1,0x11,0,0x50,in_r3), (ushort)psVar1[0x23] != uVar4)) {
    FUN_0e073870();
  }
  psVar1 = DAT_0e073a20;
  FUN_0e07359c(DAT_0e073a24,DAT_0e073a20,0x2d0);
  if ((*psVar1 != 0x2d0) || (uVar4 = FUN_0e08059e(psVar1,0xb0,0), (ushort)psVar1[0x161] != uVar4)) {
    FUN_0e0885fc(DAT_0e073a20,DAT_0e073a28,0x2d0);
  }
  iVar9 = DAT_0e073a2c;
  FUN_0e068cc8();
  FUN_0e07359c(0x1a8000,iVar9,0x570);
  uVar4 = FUN_0e08059e(iVar9,0x15a,0);
  if (*(ushort *)(iVar9 + 0x56a) != uVar4) {
    FUN_0e08864a(iVar9,0,0x570);
  }
  FUN_0e06ef54();
  iVar9 = 0;
  FUN_0e070a24();
  psVar10 = DAT_0e073a20;
  puVar11 = DAT_0e073a30;
  do {
    uVar3 = FUN_0e06ffa8(*(undefined1 *)((int)psVar10 + 0x55));
    iVar9 = iVar9 + 1;
    *puVar11 = uVar3;
    psVar10 = (short *)((int)psVar10 + 0xe9);
    puVar11 = puVar11 + 1;
  } while (iVar9 != 3);
  uVar4 = (uint)*(byte *)(psVar1 + 2);
  puVar5 = DAT_0e073a34;
  puVar7 = (undefined4 *)((int)psVar1 + uVar4 * 0xe9 + 0x3f);
  do {
    puVar8 = puVar7 + 1;
    puVar6 = puVar5 + 1;
    *puVar5 = *puVar7;
    puVar5 = puVar6;
    puVar7 = puVar8;
  } while (puVar8 != (undefined4 *)((int)psVar1 + uVar4 * 0xe9 + 0x5f));
  *(undefined1 *)puVar6 = *(undefined1 *)puVar8;
  puVar2 = DAT_0e073a38;
  *DAT_0e073a38 = *(undefined2 *)((int)psVar1 + uVar4 * 0xe9 + 0x37);
  puVar2[1] = *(undefined2 *)((int)psVar1 + uVar4 * 0xe9 + 0x39);
  return;
}

