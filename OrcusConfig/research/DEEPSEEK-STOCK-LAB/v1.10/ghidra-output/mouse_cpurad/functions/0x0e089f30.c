
/* WARNING: Control flow encountered bad instruction data */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0e089f30(undefined4 param_1,int param_2,uint *param_3,undefined4 param_4,uint *param_5)

{
  int *piVar1;
  int *piVar2;
  uint *puVar3;
  uint uVar4;
  int unaff_r5;
  uint unaff_r6;
  int unaff_r7;
  int iVar5;
  bool bVar6;
  bool bVar7;
  undefined1 in_q8 [16];
  undefined1 in_q12 [16];
  int in_stack_0000013c;
  uint in_stack_000003c0;
  
  do {
    *(char *)(unaff_r6 + 0x11) = (char)unaff_r5;
    *(char *)(*(int *)(unaff_r5 + 0x14) + 0x11) = (char)unaff_r6;
    *(int *)(unaff_r5 + 100) = unaff_r7;
    uVar4 = param_3[1];
    *(uint **)(unaff_r6 + 0x54) = param_3;
    *(int *)(uVar4 + 0x44) = param_2;
    uRam0000007b = SUB41(param_3,0);
    *(char *)(unaff_r6 + 0x11) = (char)uVar4;
    iVar5 = *(int *)(unaff_r5 + 100);
    *(undefined4 *)(uVar4 + 0x50) = 0x66;
    *(uint *)(unaff_r6 + 0x54) = unaff_r6;
    *(char *)(unaff_r5 + 0x11) = (char)unaff_r6;
    piVar1 = *(int **)(uVar4 + 0x14);
    uVar4 = param_3[1];
    *(uint **)(unaff_r6 + 0x54) = param_3;
    *(int **)(uVar4 + 0x44) = piVar1;
    *(short *)(iVar5 + 0x1e) = (short)param_3;
    bVar6 = (in_stack_000003c0 & 0x80000000) != 0;
    bVar7 = in_stack_000003c0 << 1 == 0;
    *piVar1 = in_stack_000003c0 << 1;
    piVar1[1] = (int)piVar1;
    piVar1[2] = (int)param_5;
    piVar1[3] = in_stack_000003c0;
    piVar1[4] = unaff_r6;
    piVar1[5] = iVar5;
    piVar2 = (int *)0x0;
    puVar3 = param_3;
    if (piVar1 == (int *)0x0) {
LAB_0e089fb2:
      if (!bVar6 || bVar7) {
        param_5 = (uint *)0x37;
      }
      *piVar2 = unaff_r6 << 7;
      piVar2[1] = (int)piVar2;
      *puVar3 = *(uint *)(iVar5 + (int)param_5);
      puVar3[1] = (uint)piVar2;
      puVar3[2] = unaff_r6 << 3;
      puVar3[3] = unaff_r6;
                    /* WARNING: Bad instruction - Truncating control flow here */
      halt_baddata();
    }
    param_5 = (uint *)(iVar5 * 8);
    in_q12 = vcx3(5,0xf,in_q12,in_q8,in_q12,0,0x20,1);
    *piVar1 = unaff_r6 << 4;
    piVar1[1] = (int)piVar1;
    piVar1[2] = in_stack_0000013c;
    piVar1[3] = unaff_r6 << 3;
    piVar1[4] = unaff_r6;
    piVar1[5] = iVar5;
    if (piVar1 == (int *)0x0) {
      halt_baddata();
    }
    *(short *)(param_5 + 6) = (short)in_stack_0000013c;
    piVar2 = (int *)((int)piVar1 >> 1);
    *piVar2 = (int)piVar2;
    piVar2[1] = unaff_r6 << 3;
    *piVar2 = unaff_r6 << 3;
    piVar2[1] = *(int *)(((int)piVar1 >> 6) + 0x4c);
    piVar2[2] = (int)param_3;
    piVar2 = (int *)((uint)((int)piVar1 >> 9) >> 0x14);
    bVar6 = (unaff_r6 & 0x20000000) != 0;
    bVar7 = unaff_r6 << 3 == 0;
    *param_3 = (int)piVar1 >> 9;
    param_3[1] = (uint)piVar2;
    param_3[2] = unaff_r6 << 3;
    param_3[3] = unaff_r6;
    unaff_r7 = iRam0e08a378;
    puVar3 = param_3 + 4;
    WaitForInterrupt();
    iVar5 = iRam0e08a378;
    if (bVar6 && !bVar7) {
      param_5 = *(uint **)(unaff_r6 + 0x7c);
      goto LAB_0e089fb2;
    }
    if (bVar7) goto LAB_0e089fb2;
    _MasterStackPointer = 0;
    _MemManage = 0;
    _Reserved2 = 0;
    param_3 = (uint *)(uint)_Reserved5;
    uVar4 = (uint)*(short *)((int)puVar3 + unaff_r6);
    iVar5 = unaff_r6 * 0x100;
    unaff_r5 = iRam0e08a378 * 2;
    *(uint **)(iVar5 + 0x14) = param_3;
    *(undefined1 *)(uVar4 + 0x11) = 0;
    *(char *)(iVar5 + 9) = (char)unaff_r5;
    param_2 = (int)*(short *)(unaff_r7 * 3);
    *(int *)(iVar5 + 0x44) = param_2;
    *(uint **)(uVar4 + 0x54) = param_3;
    *(int *)(*(int *)(uVar4 + 4) + 0x44) = param_2;
    unaff_r6 = uVar4;
    param_5 = puVar3;
  } while( true );
}

