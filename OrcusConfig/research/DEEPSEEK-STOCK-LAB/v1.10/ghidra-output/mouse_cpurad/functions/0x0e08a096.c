
/* WARNING: Control flow encountered bad instruction data */

void FUN_0e08a096(uint param_1,int *param_2,uint *param_3,int param_4)

{
  ushort uVar1;
  short sVar2;
  undefined1 uVar3;
  undefined2 uVar4;
  undefined2 *puVar5;
  uint *puVar6;
  int iVar7;
  int *piVar8;
  int *piVar9;
  undefined4 uVar10;
  uint uVar11;
  int iVar12;
  uint *puVar13;
  int iVar14;
  int iVar15;
  int unaff_r5;
  int unaff_r6;
  uint uVar16;
  uint uVar17;
  int unaff_r8;
  bool bVar18;
  bool bVar19;
  undefined1 in_q0 [16];
  undefined1 auVar20 [16];
  undefined8 in_d6;
  undefined8 unaff_d9;
  undefined1 in_q8 [16];
  undefined1 in_q12 [16];
  int in_stack_0000013c;
  uint in_stack_000003c0;
  
  while( true ) {
    uVar17 = param_1 >> 0x18;
    if ((param_1 >> 0x17 & 1) != 0 && uVar17 != 0) break;
    iVar15 = unaff_r5 + unaff_r8;
    *(uint *)(param_1 + 0x50) = param_1;
    *(int *)(param_1 + 100) = unaff_r6;
    *(int *)(param_1 + 0x34) = iVar15;
    *(undefined1 *)(unaff_r6 + 9) = 0x74;
    *(uint *)(iVar15 + 0x34) = uVar17;
    uVar3 = (undefined1)iVar15;
    *(undefined1 *)(param_1 + 0xd) = uVar3;
    uVar16 = param_3[1];
    *(uint **)(unaff_r6 + 0x54) = param_3;
    *(int **)(uVar16 + 0x44) = param_2;
    *(undefined2 *)(uVar16 + 0x73) = 0x73;
    *(uint *)(iVar15 + 0x54) = uVar16;
    *(undefined1 *)(uVar16 + 1) = uVar3;
    uVar10 = *(undefined4 *)(uVar16 + 0x34);
    *(undefined1 *)(uVar16 + 0x15) = uVar3;
    iVar12 = *(int *)(uVar16 + 4);
    *(int *)(uVar16 + 0x34) = iVar15;
    uVar16 = param_3[1];
    *(uint **)(unaff_r6 + 0x54) = param_3;
    *(undefined4 *)(uVar16 + 0x44) = uVar10;
    *(undefined2 *)(uVar16 + 0x6b) = 0x6b;
    iVar7 = iRam0e08a170;
    *(uint *)(iVar12 + iRam0e08a170) = uVar17;
    *(uint **)(unaff_r6 + 0x54) = param_3;
    *(undefined4 *)(unaff_r6 + 0x14) = 0x6b;
    *(uint **)(unaff_r6 + 0x54) = param_3;
    uVar3 = (undefined1)(param_1 >> 0x18);
    *(undefined1 *)(iVar12 + iVar7) = uVar3;
    *(undefined1 *)(iVar15 + 9) = 0x6b;
    *(int *)(uVar16 + 0x14) = iVar15;
    iVar14 = uVar16 * 2;
    *(int *)(iVar15 + 0x14) = iVar15;
    *(char *)(iVar14 + 9) = (char)iVar12;
    *(int *)(iVar7 + 0x14) = iVar15;
    param_2 = *(int **)(iVar15 + 100);
    *(undefined1 *)(iVar14 + 0x6f) = 0x6f;
    *(undefined1 *)(iVar15 + 9) = 0x6f;
    *(int *)(iVar14 + 0x14) = iVar15;
    *(undefined1 *)(unaff_r6 + 0x11) = *(undefined1 *)(unaff_r6 + 5);
    unaff_r5 = *(int *)(uVar16 * 4 + 0x54);
    *(uint *)(unaff_r5 + 0x44) = uVar17;
    uVar16 = param_3[1];
    *(uint **)(unaff_r6 + 0x54) = param_3;
    *(int **)(uVar16 + 0x44) = param_2;
    uRam000000ca = 0x65;
    param_3 = *(uint **)(unaff_r6 + 0x74);
    iVar7 = *(int *)(unaff_r6 + 0x74);
    param_4 = *(int *)(iVar7 + 0x54);
    *(undefined1 *)(unaff_r6 + 9) = 100;
    *(uint *)(unaff_r5 + 0x34) = uVar17;
    *(char *)(iVar7 + 0xd) = (char)unaff_r5;
    uVar17 = param_3[1];
    *(uint **)(unaff_r6 + 0x54) = param_3;
    *(int **)(uVar17 + 0x44) = param_2;
    uRam000000e6 = 0x73;
    unaff_r6 = (int)*(short *)(unaff_r5 + 0x73);
    *(uint *)(unaff_r6 + 0x54) = uVar17;
    *(char *)(unaff_r6 + 0x11) = (char)param_4;
    *(undefined1 *)(param_4 + (int)param_2) = uVar3;
    *(undefined1 *)(unaff_r5 + 9) = 0x73;
    *(int *)(uVar17 + 0x14) = unaff_r5;
    param_1 = 0x730;
  }
  if ((param_1 >> 0x17 & 1) != 0 && param_1 >> 0x18 != 0) {
    *(uint **)(param_1 + 0x50) = param_3;
    *(int *)(param_1 * 0x10000000 + 0x50) = param_4;
    auVar20 = VectorAdd(in_q0,unaff_d9,4,1);
    VectorRoundShiftLeft(auVar20._0_8_,4,in_d6);
    *(undefined2 *)(param_1 * 0x400 + 8) = 0;
    *(uint *)(param_1 << 0x1b) = param_1 * 0x400;
                    /* WARNING: Bad instruction - Truncating control flow here */
    halt_baddata();
  }
  if (!SBORROW4(unaff_r5,0x8d)) {
    *(char *)(param_4 + DAT_0e08a1c8) = (char)param_3;
    iVar7 = DAT_0e08a1d0;
    *(char *)(param_4 + DAT_0e08a1d0) = (char)param_3;
    *(short *)((int)param_3 * (int)param_3 + iVar7) = (short)iVar7;
    *(char *)(param_1 + 0x14) = (char)param_1;
    *(int *)((param_1 >> 0x18) + 0x24) = param_4;
                    /* WARNING: Bad instruction - Truncating control flow here */
    halt_baddata();
  }
  uVar17 = param_1 >> 0x18;
  uVar16 = param_1 >> 0x18;
  do {
    puVar5 = (undefined2 *)(((uint)param_2 >> 0x18) * 0x10);
    uVar4 = SUB42(puVar5,0);
    *puVar5 = uVar4;
    puVar5[8] = uVar4;
    puVar5[0x10] = uVar4;
    uVar1 = *(ushort *)((ushort)puVar5[0x10] + 0x30);
    puVar6 = (uint *)(uint)uVar1;
    sVar2 = *(short *)((int)param_3 + uVar17);
    uVar11 = (uint)sVar2;
    iVar12 = uVar17 * 0x100;
    iVar14 = uVar16 * 2;
    *(uint **)(iVar12 + 0x14) = puVar6;
    *(undefined1 *)(uVar11 + 0x11) = 0;
    *(char *)(iVar12 + 9) = (char)iVar14;
    iVar7 = (int)*(short *)(uVar16 * 3);
    *(int *)(iVar12 + 0x44) = iVar7;
    *(uint **)(uVar11 + 0x54) = puVar6;
    *(int *)(*(int *)(uVar11 + 4) + 0x44) = iVar7;
    *(char *)(uVar11 + 0x11) = (char)iVar14;
    uVar3 = (undefined1)sVar2;
    *(undefined1 *)(*(int *)(iVar14 + 0x14) + 0x11) = uVar3;
    *(uint *)(iVar14 + 100) = uVar16;
    uVar17 = puVar6[1];
    *(uint **)(uVar11 + 0x54) = puVar6;
    *(int *)(uVar17 + 0x44) = iVar7;
    uRam0000007b = (undefined1)uVar1;
    *(char *)(uVar11 + 0x11) = (char)uVar17;
    uVar16 = *(uint *)(iVar14 + 100);
    *(undefined4 *)(uVar17 + 0x50) = 0x66;
    *(uint *)(uVar11 + 0x54) = uVar11;
    *(undefined1 *)(iVar14 + 0x11) = uVar3;
    piVar8 = *(int **)(uVar17 + 0x14);
    uVar17 = puVar6[1];
    *(uint **)(uVar11 + 0x54) = puVar6;
    *(int **)(uVar17 + 0x44) = piVar8;
    *(ushort *)(uVar16 + 0x1e) = uVar1;
    bVar18 = (in_stack_000003c0 & 0x80000000) != 0;
    bVar19 = in_stack_000003c0 << 1 == 0;
    *piVar8 = in_stack_000003c0 << 1;
    piVar8[1] = (int)piVar8;
    piVar8[2] = (int)param_3;
    piVar8[3] = in_stack_000003c0;
    piVar8[4] = uVar11;
    piVar8[5] = uVar16;
    param_2 = (int *)0x0;
    puVar13 = param_3;
    if (piVar8 == (int *)0x0) break;
    puVar13 = (uint *)(uVar16 * 8);
    in_q12 = vcx3(5,0xf,in_q12,in_q8,in_q12,0,0x20,1);
    *piVar8 = uVar11 << 4;
    piVar8[1] = (int)piVar8;
    piVar8[2] = in_stack_0000013c;
    piVar8[3] = uVar11 << 3;
    piVar8[4] = uVar11;
    piVar8[5] = uVar16;
    if (piVar8 == (int *)0x0) {
      halt_baddata();
    }
    *(short *)(puVar13 + 6) = (short)in_stack_0000013c;
    piVar9 = (int *)((int)piVar8 >> 1);
    *piVar9 = (int)piVar9;
    piVar9[1] = uVar11 << 3;
    *piVar9 = uVar11 << 3;
    piVar9[1] = *(int *)(((int)piVar8 >> 6) + 0x4c);
    piVar9[2] = (int)puVar6;
    param_2 = (int *)((uint)((int)piVar8 >> 9) >> 0x14);
    bVar18 = (uVar11 & 0x20000000) != 0;
    bVar19 = uVar11 << 3 == 0;
    *puVar6 = (int)piVar8 >> 9;
    puVar6[1] = (uint)param_2;
    puVar6[2] = uVar11 << 3;
    puVar6[3] = uVar11;
    puVar6 = puVar6 + 4;
    WaitForInterrupt();
    uVar16 = uRam0e08a378;
    if (bVar18 && !bVar19) {
      puVar13 = *(uint **)(uVar11 + 0x7c);
      break;
    }
    param_3 = puVar6;
    uVar17 = uVar11;
  } while (!bVar19);
  if (!bVar18 || bVar19) {
    puVar13 = (uint *)0x37;
  }
  *param_2 = uVar11 << 7;
  param_2[1] = (int)param_2;
  *puVar6 = *(uint *)(uVar16 + (int)puVar13);
  puVar6[1] = (uint)param_2;
  puVar6[2] = uVar11 << 3;
  puVar6[3] = uVar11;
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}

