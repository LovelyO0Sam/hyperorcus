
/* WARNING: Control flow encountered bad instruction data */

void FUN_0e08a080(uint param_1,int *param_2,uint *param_3,int param_4)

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
  uint uVar13;
  uint *puVar14;
  uint unaff_r4;
  int iVar15;
  int iVar16;
  int unaff_r5;
  int iVar17;
  uint uVar18;
  uint unaff_r7;
  int unaff_r8;
  bool bVar19;
  bool bVar20;
  undefined1 in_q0 [16];
  undefined1 auVar21 [16];
  undefined8 in_d6;
  undefined8 unaff_d9;
  undefined1 in_q8 [16];
  undefined1 in_q12 [16];
  int in_stack_0000013c;
  uint in_stack_000003c0;
  
  while( true ) {
    *(short *)(param_1 * 2) = (short)param_1;
    iVar17 = (int)*(short *)(param_1 + unaff_r5);
    *(uint *)(iVar17 + 0x54) = unaff_r4;
    *(char *)(iVar17 + 0x11) = (char)param_4;
    *(char *)(param_4 + (int)param_2) = (char)unaff_r7;
    *(char *)(unaff_r5 + 9) = (char)param_1;
    *(int *)(unaff_r4 + 0x14) = unaff_r5;
    iVar7 = param_1 * 0x10;
    unaff_r7 = (param_1 & 0xfffffff) >> 0x14;
    if (((param_1 & 0xfffffff) >> 0x13 & 1) != 0 && unaff_r7 != 0) break;
    iVar16 = unaff_r5 + unaff_r8;
    *(int *)(iVar7 + 0x50) = iVar7;
    *(int *)(iVar7 + 100) = iVar17;
    *(int *)(iVar7 + 0x34) = iVar16;
    *(undefined1 *)(iVar17 + 9) = 0x74;
    *(uint *)(iVar16 + 0x34) = unaff_r7;
    uVar3 = (undefined1)iVar16;
    *(undefined1 *)(iVar7 + 0xd) = uVar3;
    uVar13 = param_3[1];
    *(uint **)(iVar17 + 0x54) = param_3;
    *(int **)(uVar13 + 0x44) = param_2;
    *(undefined2 *)(uVar13 + 0x73) = 0x73;
    *(uint *)(iVar16 + 0x54) = uVar13;
    *(undefined1 *)(uVar13 + 1) = uVar3;
    uVar10 = *(undefined4 *)(uVar13 + 0x34);
    *(undefined1 *)(uVar13 + 0x15) = uVar3;
    iVar12 = *(int *)(uVar13 + 4);
    *(int *)(uVar13 + 0x34) = iVar16;
    uVar13 = param_3[1];
    *(uint **)(iVar17 + 0x54) = param_3;
    *(undefined4 *)(uVar13 + 0x44) = uVar10;
    *(undefined2 *)(uVar13 + 0x6b) = 0x6b;
    iVar15 = iRam0e08a170;
    *(uint *)(iVar12 + iRam0e08a170) = unaff_r7;
    *(uint **)(iVar17 + 0x54) = param_3;
    *(undefined4 *)(iVar17 + 0x14) = 0x6b;
    *(uint **)(iVar17 + 0x54) = param_3;
    *(char *)(iVar12 + iVar15) = (char)((uint)iVar7 >> 0x18);
    *(undefined1 *)(iVar16 + 9) = 0x6b;
    *(int *)(uVar13 + 0x14) = iVar16;
    iVar7 = uVar13 * 2;
    *(int *)(iVar16 + 0x14) = iVar16;
    *(char *)(iVar7 + 9) = (char)iVar12;
    *(int *)(iVar15 + 0x14) = iVar16;
    param_2 = *(int **)(iVar16 + 100);
    *(undefined1 *)(iVar7 + 0x6f) = 0x6f;
    *(undefined1 *)(iVar16 + 9) = 0x6f;
    *(int *)(iVar7 + 0x14) = iVar16;
    *(undefined1 *)(iVar17 + 0x11) = *(undefined1 *)(iVar17 + 5);
    unaff_r5 = *(int *)(uVar13 * 4 + 0x54);
    *(uint *)(unaff_r5 + 0x44) = unaff_r7;
    uVar13 = param_3[1];
    *(uint **)(iVar17 + 0x54) = param_3;
    *(int **)(uVar13 + 0x44) = param_2;
    uRam000000ca = 0x65;
    param_3 = *(uint **)(iVar17 + 0x74);
    iVar7 = *(int *)(iVar17 + 0x74);
    param_4 = *(int *)(iVar7 + 0x54);
    *(undefined1 *)(iVar17 + 9) = 100;
    *(uint *)(unaff_r5 + 0x34) = unaff_r7;
    *(char *)(iVar7 + 0xd) = (char)unaff_r5;
    param_1 = 0x73;
    unaff_r4 = param_3[1];
    *(uint **)(iVar17 + 0x54) = param_3;
    *(int **)(unaff_r4 + 0x44) = param_2;
  }
  if (((param_1 & 0xfffffff) >> 0x13 & 1) != 0 && (param_1 & 0xfffffff) >> 0x14 != 0) {
    *(uint **)(iVar7 + 0x50) = param_3;
    auVar21 = VectorAdd(in_q0,unaff_d9,4,1);
    VectorRoundShiftLeft(auVar21._0_8_,4,in_d6);
    iRam00000050 = param_4;
    *(undefined2 *)(param_1 * 0x4000 + 8) = 0;
    *(uint *)(param_1 << 0x1f) = param_1 * 0x4000;
                    /* WARNING: Bad instruction - Truncating control flow here */
    halt_baddata();
  }
  if (!SBORROW4(unaff_r5,0x8d)) {
    *(char *)(param_4 + DAT_0e08a1c8) = (char)param_3;
    iVar17 = DAT_0e08a1d0;
    *(char *)(param_4 + DAT_0e08a1d0) = (char)param_3;
    *(short *)((int)param_3 * (int)param_3 + iVar17) = (short)iVar17;
    *(char *)(iVar7 + 0x14) = (char)iVar7;
    *(int *)(((param_1 & 0xfffffff) >> 0x14) + 0x24) = param_4;
                    /* WARNING: Bad instruction - Truncating control flow here */
    halt_baddata();
  }
  uVar13 = (param_1 & 0xfffffff) >> 0x14;
  uVar18 = (param_1 & 0xfffffff) >> 0x14;
  do {
    puVar5 = (undefined2 *)(((uint)param_2 >> 0x18) * 0x10);
    uVar4 = SUB42(puVar5,0);
    *puVar5 = uVar4;
    puVar5[8] = uVar4;
    puVar5[0x10] = uVar4;
    uVar1 = *(ushort *)((ushort)puVar5[0x10] + 0x30);
    puVar6 = (uint *)(uint)uVar1;
    sVar2 = *(short *)((int)param_3 + uVar13);
    uVar11 = (uint)sVar2;
    iVar17 = uVar13 * 0x100;
    iVar15 = uVar18 * 2;
    *(uint **)(iVar17 + 0x14) = puVar6;
    *(undefined1 *)(uVar11 + 0x11) = 0;
    *(char *)(iVar17 + 9) = (char)iVar15;
    iVar7 = (int)*(short *)(uVar18 * 3);
    *(int *)(iVar17 + 0x44) = iVar7;
    *(uint **)(uVar11 + 0x54) = puVar6;
    *(int *)(*(int *)(uVar11 + 4) + 0x44) = iVar7;
    *(char *)(uVar11 + 0x11) = (char)iVar15;
    uVar3 = (undefined1)sVar2;
    *(undefined1 *)(*(int *)(iVar15 + 0x14) + 0x11) = uVar3;
    *(uint *)(iVar15 + 100) = uVar18;
    uVar13 = puVar6[1];
    *(uint **)(uVar11 + 0x54) = puVar6;
    *(int *)(uVar13 + 0x44) = iVar7;
    uRam0000007b = (undefined1)uVar1;
    *(char *)(uVar11 + 0x11) = (char)uVar13;
    uVar18 = *(uint *)(iVar15 + 100);
    *(undefined4 *)(uVar13 + 0x50) = 0x66;
    *(uint *)(uVar11 + 0x54) = uVar11;
    *(undefined1 *)(iVar15 + 0x11) = uVar3;
    piVar8 = *(int **)(uVar13 + 0x14);
    uVar13 = puVar6[1];
    *(uint **)(uVar11 + 0x54) = puVar6;
    *(int **)(uVar13 + 0x44) = piVar8;
    *(ushort *)(uVar18 + 0x1e) = uVar1;
    bVar19 = (in_stack_000003c0 & 0x80000000) != 0;
    bVar20 = in_stack_000003c0 << 1 == 0;
    *piVar8 = in_stack_000003c0 << 1;
    piVar8[1] = (int)piVar8;
    piVar8[2] = (int)param_3;
    piVar8[3] = in_stack_000003c0;
    piVar8[4] = uVar11;
    piVar8[5] = uVar18;
    param_2 = (int *)0x0;
    puVar14 = param_3;
    if (piVar8 == (int *)0x0) break;
    puVar14 = (uint *)(uVar18 * 8);
    in_q12 = vcx3(5,0xf,in_q12,in_q8,in_q12,0,0x20,1);
    *piVar8 = uVar11 << 4;
    piVar8[1] = (int)piVar8;
    piVar8[2] = in_stack_0000013c;
    piVar8[3] = uVar11 << 3;
    piVar8[4] = uVar11;
    piVar8[5] = uVar18;
    if (piVar8 == (int *)0x0) {
      halt_baddata();
    }
    *(short *)(puVar14 + 6) = (short)in_stack_0000013c;
    piVar9 = (int *)((int)piVar8 >> 1);
    *piVar9 = (int)piVar9;
    piVar9[1] = uVar11 << 3;
    *piVar9 = uVar11 << 3;
    piVar9[1] = *(int *)(((int)piVar8 >> 6) + 0x4c);
    piVar9[2] = (int)puVar6;
    param_2 = (int *)((uint)((int)piVar8 >> 9) >> 0x14);
    bVar19 = (uVar11 & 0x20000000) != 0;
    bVar20 = uVar11 << 3 == 0;
    *puVar6 = (int)piVar8 >> 9;
    puVar6[1] = (uint)param_2;
    puVar6[2] = uVar11 << 3;
    puVar6[3] = uVar11;
    puVar6 = puVar6 + 4;
    WaitForInterrupt();
    uVar18 = uRam0e08a378;
    if (bVar19 && !bVar20) {
      puVar14 = *(uint **)(uVar11 + 0x7c);
      break;
    }
    param_3 = puVar6;
    uVar13 = uVar11;
  } while (!bVar20);
  if (!bVar19 || bVar20) {
    puVar14 = (uint *)0x37;
  }
  *param_2 = uVar11 << 7;
  param_2[1] = (int)param_2;
  *puVar6 = *(uint *)(uVar18 + (int)puVar14);
  puVar6[1] = (uint)param_2;
  puVar6[2] = uVar11 << 3;
  puVar6[3] = uVar11;
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}

