
/* WARNING: Control flow encountered bad instruction data */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0e089f46(int param_1,undefined4 param_2,uint *param_3,undefined4 param_4,uint *param_5)

{
  short sVar1;
  int iVar2;
  int *piVar3;
  int *piVar4;
  uint *puVar5;
  int iVar6;
  uint unaff_r4;
  uint uVar7;
  int unaff_r5;
  uint unaff_r6;
  int iVar8;
  bool bVar9;
  bool bVar10;
  undefined1 in_q8 [16];
  undefined1 in_q12 [16];
  int in_stack_0000013c;
  uint in_stack_000003c0;
  
  do {
    *(char *)(param_1 + 0x15) = (char)param_3;
    *(char *)(unaff_r6 + 0x11) = (char)unaff_r4;
    iVar8 = *(int *)(unaff_r5 + 100);
    *(int *)(unaff_r4 + 0x50) = param_1;
    *(uint *)(unaff_r6 + 0x54) = unaff_r6;
    *(char *)(unaff_r5 + 0x11) = (char)unaff_r6;
    piVar3 = *(int **)(unaff_r4 + 0x14);
    uVar7 = param_3[1];
    *(uint **)(unaff_r6 + 0x54) = param_3;
    *(int **)(uVar7 + 0x44) = piVar3;
    *(short *)(iVar8 + 0x1e) = (short)param_3;
    bVar9 = (in_stack_000003c0 & 0x80000000) != 0;
    bVar10 = in_stack_000003c0 << 1 == 0;
    *piVar3 = in_stack_000003c0 << 1;
    piVar3[1] = (int)piVar3;
    piVar3[2] = (int)param_5;
    piVar3[3] = in_stack_000003c0;
    piVar3[4] = unaff_r6;
    piVar3[5] = iVar8;
    piVar4 = (int *)0x0;
    puVar5 = param_3;
    if (piVar3 == (int *)0x0) {
LAB_0e089fb2:
      if (!bVar9 || bVar10) {
        param_5 = (uint *)0x37;
      }
      *piVar4 = unaff_r6 << 7;
      piVar4[1] = (int)piVar4;
      *puVar5 = *(uint *)(iVar8 + (int)param_5);
      puVar5[1] = (uint)piVar4;
      puVar5[2] = unaff_r6 << 3;
      puVar5[3] = unaff_r6;
                    /* WARNING: Bad instruction - Truncating control flow here */
      halt_baddata();
    }
    param_5 = (uint *)(iVar8 * 8);
    in_q12 = vcx3(5,0xf,in_q12,in_q8,in_q12,0,0x20,1);
    *piVar3 = unaff_r6 << 4;
    piVar3[1] = (int)piVar3;
    piVar3[2] = in_stack_0000013c;
    piVar3[3] = unaff_r6 << 3;
    piVar3[4] = unaff_r6;
    piVar3[5] = iVar8;
    if (piVar3 == (int *)0x0) {
      halt_baddata();
    }
    *(short *)(param_5 + 6) = (short)in_stack_0000013c;
    piVar4 = (int *)((int)piVar3 >> 1);
    *piVar4 = (int)piVar4;
    piVar4[1] = unaff_r6 << 3;
    *piVar4 = unaff_r6 << 3;
    piVar4[1] = *(int *)(((int)piVar3 >> 6) + 0x4c);
    piVar4[2] = (int)param_3;
    piVar4 = (int *)((uint)((int)piVar3 >> 9) >> 0x14);
    bVar9 = (unaff_r6 & 0x20000000) != 0;
    bVar10 = unaff_r6 << 3 == 0;
    *param_3 = (int)piVar3 >> 9;
    param_3[1] = (uint)piVar4;
    param_3[2] = unaff_r6 << 3;
    param_3[3] = unaff_r6;
    iVar8 = iRam0e08a378;
    puVar5 = param_3 + 4;
    WaitForInterrupt();
    if (bVar9 && !bVar10) {
      param_5 = *(uint **)(unaff_r6 + 0x7c);
      goto LAB_0e089fb2;
    }
    if (bVar10) goto LAB_0e089fb2;
    _MasterStackPointer = 0;
    _MemManage = 0;
    _Reserved2 = 0;
    param_3 = (uint *)(uint)_Reserved5;
    sVar1 = *(short *)((int)puVar5 + unaff_r6);
    uVar7 = (uint)sVar1;
    iVar6 = unaff_r6 * 0x100;
    unaff_r5 = iRam0e08a378 * 2;
    *(uint **)(iVar6 + 0x14) = param_3;
    *(undefined1 *)(uVar7 + 0x11) = 0;
    *(char *)(iVar6 + 9) = (char)unaff_r5;
    iVar2 = (int)*(short *)(iVar8 * 3);
    *(int *)(iVar6 + 0x44) = iVar2;
    *(uint **)(uVar7 + 0x54) = param_3;
    *(int *)(*(int *)(uVar7 + 4) + 0x44) = iVar2;
    *(char *)(uVar7 + 0x11) = (char)unaff_r5;
    *(char *)(*(int *)(unaff_r5 + 0x14) + 0x11) = (char)sVar1;
    *(int *)(unaff_r5 + 100) = iVar8;
    param_1 = 0x66;
    unaff_r4 = param_3[1];
    *(uint **)(uVar7 + 0x54) = param_3;
    *(int *)(unaff_r4 + 0x44) = iVar2;
    unaff_r6 = uVar7;
    param_5 = puVar5;
  } while( true );
}

