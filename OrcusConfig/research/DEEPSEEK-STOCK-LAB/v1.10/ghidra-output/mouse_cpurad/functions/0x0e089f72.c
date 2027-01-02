
/* WARNING: Control flow encountered bad instruction data */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0e089f72(undefined4 param_1,int *param_2,uint *param_3)

{
  short sVar1;
  undefined1 uVar2;
  ushort uVar3;
  int iVar4;
  int iVar5;
  int *piVar6;
  uint uVar7;
  uint *puVar8;
  int iVar9;
  uint uVar10;
  int iVar11;
  int unaff_r5;
  uint unaff_r6;
  int unaff_r7;
  bool bVar12;
  bool bVar13;
  uint *puVar14;
  undefined1 in_q8 [16];
  undefined1 in_q12 [16];
  int in_stack_0000013c;
  uint in_stack_000003c0;
  
  while( true ) {
    in_q12 = vcx3(5,0xf,in_q12,in_q8,in_q12,0,0x20,1);
    *param_2 = unaff_r5 << 1;
    param_2[1] = (int)param_2;
    param_2[2] = in_stack_0000013c;
    param_2[3] = unaff_r5;
    param_2[4] = unaff_r6;
    param_2[5] = unaff_r7;
    if (param_2 == (int *)0x0) {
                    /* WARNING: Bad instruction - Truncating control flow here */
      halt_baddata();
    }
    *(short *)((uint *)(unaff_r7 * 8) + 6) = (short)in_stack_0000013c;
    piVar6 = (int *)((int)param_2 >> 1);
    *piVar6 = (int)piVar6;
    piVar6[1] = unaff_r6 << 3;
    *piVar6 = unaff_r6 << 3;
    piVar6[1] = *(int *)(((int)param_2 >> 6) + 0x4c);
    piVar6[2] = (int)param_3;
    piVar6 = (int *)((uint)((int)param_2 >> 9) >> 0x14);
    bVar12 = (unaff_r6 & 0x20000000) != 0;
    bVar13 = unaff_r6 << 3 == 0;
    *param_3 = (int)param_2 >> 9;
    param_3[1] = (uint)piVar6;
    param_3[2] = unaff_r6 << 3;
    param_3[3] = unaff_r6;
    iVar4 = iRam0e08a378;
    uVar3 = _Reserved5;
    puVar14 = param_3 + 4;
    WaitForInterrupt();
    param_3 = puVar14;
    uVar7 = unaff_r6;
    if (bVar12 && !bVar13) break;
    puVar8 = (uint *)(unaff_r7 * 8);
    unaff_r7 = iRam0e08a378;
    if (bVar13) goto LAB_0e089fb2;
    _MasterStackPointer = 0;
    _MemManage = 0;
    _Reserved2 = 0;
    param_3 = (uint *)(uint)_Reserved5;
    sVar1 = *(short *)((int)puVar14 + unaff_r6);
    uVar7 = (uint)sVar1;
    iVar9 = unaff_r6 * 0x100;
    iVar11 = iRam0e08a378 * 2;
    *(uint **)(iVar9 + 0x14) = param_3;
    *(undefined1 *)(uVar7 + 0x11) = 0;
    *(char *)(iVar9 + 9) = (char)iVar11;
    iVar5 = (int)*(short *)(iVar4 * 3);
    *(int *)(iVar9 + 0x44) = iVar5;
    *(uint **)(uVar7 + 0x54) = param_3;
    *(int *)(*(int *)(uVar7 + 4) + 0x44) = iVar5;
    *(char *)(uVar7 + 0x11) = (char)iVar11;
    uVar2 = (undefined1)sVar1;
    *(undefined1 *)(*(int *)(iVar11 + 0x14) + 0x11) = uVar2;
    *(int *)(iVar11 + 100) = iVar4;
    uVar10 = param_3[1];
    *(uint **)(uVar7 + 0x54) = param_3;
    *(int *)(uVar10 + 0x44) = iVar5;
    uRam0000007b = (undefined1)uVar3;
    *(char *)(uVar7 + 0x11) = (char)uVar10;
    unaff_r7 = *(int *)(iVar11 + 100);
    *(undefined4 *)(uVar10 + 0x50) = 0x66;
    *(uint *)(uVar7 + 0x54) = uVar7;
    *(undefined1 *)(iVar11 + 0x11) = uVar2;
    param_2 = *(int **)(uVar10 + 0x14);
    uVar10 = param_3[1];
    *(uint **)(uVar7 + 0x54) = param_3;
    *(int **)(uVar10 + 0x44) = param_2;
    *(ushort *)(unaff_r7 + 0x1e) = uVar3;
    bVar12 = (in_stack_000003c0 & 0x80000000) != 0;
    bVar13 = in_stack_000003c0 << 1 == 0;
    *param_2 = in_stack_000003c0 << 1;
    param_2[1] = (int)param_2;
    param_2[2] = (int)puVar14;
    param_2[3] = in_stack_000003c0;
    param_2[4] = uVar7;
    param_2[5] = unaff_r7;
    piVar6 = (int *)0x0;
    puVar8 = puVar14;
    if (param_2 == (int *)0x0) goto LAB_0e089fb2;
    unaff_r5 = uVar7 << 3;
    unaff_r6 = uVar7;
  }
  puVar8 = *(uint **)(unaff_r6 + 0x7c);
  unaff_r7 = iRam0e08a378;
LAB_0e089fb2:
  if (!bVar12 || bVar13) {
    puVar8 = (uint *)0x37;
  }
  *piVar6 = uVar7 << 7;
  piVar6[1] = (int)piVar6;
  *param_3 = *(uint *)(unaff_r7 + (int)puVar8);
  param_3[1] = (uint)piVar6;
  param_3[2] = uVar7 << 3;
  param_3[3] = uVar7;
  halt_baddata();
}

