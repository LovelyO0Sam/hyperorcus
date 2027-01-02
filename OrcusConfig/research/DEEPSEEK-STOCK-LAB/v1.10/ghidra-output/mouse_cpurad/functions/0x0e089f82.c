
/* WARNING: Control flow encountered bad instruction data */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0e089f82(undefined4 param_1,int *param_2,uint *param_3,int param_4)

{
  short sVar1;
  undefined1 uVar2;
  ushort uVar3;
  int iVar4;
  int *piVar5;
  uint uVar6;
  int iVar7;
  uint uVar8;
  uint *unaff_r4;
  int iVar9;
  int unaff_r5;
  uint unaff_r6;
  int iVar10;
  bool bVar11;
  bool bVar12;
  uint *puVar13;
  undefined1 in_q8 [16];
  undefined1 in_q12 [16];
  int in_stack_0000013c;
  uint in_stack_000003c0;
  
  while( true ) {
    *(short *)(unaff_r4 + 6) = (short)param_4;
    piVar5 = (int *)((int)param_2 >> 1);
    *piVar5 = (int)piVar5;
    piVar5[1] = unaff_r5;
    *piVar5 = unaff_r5;
    piVar5[1] = *(int *)(((int)param_2 >> 6) + 0x4c);
    piVar5[2] = (int)param_3;
    piVar5 = (int *)((uint)((int)param_2 >> 9) >> 0x14);
    bVar11 = (unaff_r6 & 0x20000000) != 0;
    bVar12 = unaff_r6 << 3 == 0;
    *param_3 = (int)param_2 >> 9;
    param_3[1] = (uint)piVar5;
    param_3[2] = unaff_r6 << 3;
    param_3[3] = unaff_r6;
    iVar10 = iRam0e08a378;
    uVar3 = _Reserved5;
    puVar13 = param_3 + 4;
    WaitForInterrupt();
    param_3 = puVar13;
    uVar6 = unaff_r6;
    if (bVar11 && !bVar12) break;
    if (bVar12) goto LAB_0e089fb2;
    _MasterStackPointer = 0;
    _MemManage = 0;
    _Reserved2 = 0;
    param_3 = (uint *)(uint)_Reserved5;
    sVar1 = *(short *)((int)puVar13 + unaff_r6);
    uVar6 = (uint)sVar1;
    iVar7 = unaff_r6 * 0x100;
    iVar9 = iRam0e08a378 * 2;
    *(uint **)(iVar7 + 0x14) = param_3;
    *(undefined1 *)(uVar6 + 0x11) = 0;
    *(char *)(iVar7 + 9) = (char)iVar9;
    iVar4 = (int)*(short *)(iVar10 * 3);
    *(int *)(iVar7 + 0x44) = iVar4;
    *(uint **)(uVar6 + 0x54) = param_3;
    *(int *)(*(int *)(uVar6 + 4) + 0x44) = iVar4;
    *(char *)(uVar6 + 0x11) = (char)iVar9;
    uVar2 = (undefined1)sVar1;
    *(undefined1 *)(*(int *)(iVar9 + 0x14) + 0x11) = uVar2;
    *(int *)(iVar9 + 100) = iVar10;
    uVar8 = param_3[1];
    *(uint **)(uVar6 + 0x54) = param_3;
    *(int *)(uVar8 + 0x44) = iVar4;
    uRam0000007b = (undefined1)uVar3;
    *(char *)(uVar6 + 0x11) = (char)uVar8;
    iVar10 = *(int *)(iVar9 + 100);
    *(undefined4 *)(uVar8 + 0x50) = 0x66;
    *(uint *)(uVar6 + 0x54) = uVar6;
    *(undefined1 *)(iVar9 + 0x11) = uVar2;
    param_2 = *(int **)(uVar8 + 0x14);
    uVar8 = param_3[1];
    *(uint **)(uVar6 + 0x54) = param_3;
    *(int **)(uVar8 + 0x44) = param_2;
    *(ushort *)(iVar10 + 0x1e) = uVar3;
    bVar11 = (in_stack_000003c0 & 0x80000000) != 0;
    bVar12 = in_stack_000003c0 << 1 == 0;
    *param_2 = in_stack_000003c0 << 1;
    param_2[1] = (int)param_2;
    param_2[2] = (int)puVar13;
    param_2[3] = in_stack_000003c0;
    param_2[4] = uVar6;
    param_2[5] = iVar10;
    piVar5 = (int *)0x0;
    unaff_r4 = puVar13;
    if (param_2 == (int *)0x0) goto LAB_0e089fb2;
    unaff_r4 = (uint *)(iVar10 << 3);
    in_q12 = vcx3(5,0xf,in_q12,in_q8,in_q12,0,0x20,1);
    *param_2 = uVar6 << 4;
    param_2[1] = (int)param_2;
    param_2[2] = in_stack_0000013c;
    param_2[3] = uVar6 << 3;
    param_2[4] = uVar6;
    param_2[5] = iVar10;
    if (param_2 == (int *)0x0) {
      halt_baddata();
    }
    unaff_r5 = uVar6 << 3;
    param_4 = in_stack_0000013c;
    unaff_r6 = uVar6;
  }
  unaff_r4 = *(uint **)(unaff_r6 + 0x7c);
LAB_0e089fb2:
  if (!bVar11 || bVar12) {
    unaff_r4 = (uint *)0x37;
  }
  *piVar5 = uVar6 << 7;
  piVar5[1] = (int)piVar5;
  *param_3 = *(uint *)(iVar10 + (int)unaff_r4);
  param_3[1] = (uint)piVar5;
  param_3[2] = uVar6 << 3;
  param_3[3] = uVar6;
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}

