
/* WARNING: Control flow encountered bad instruction data */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0e089ed6(int param_1,undefined4 param_2,uint param_3)

{
  short sVar1;
  short sVar2;
  undefined1 uVar3;
  short *psVar4;
  int iVar5;
  undefined4 uVar6;
  int unaff_r4;
  int iVar7;
  int iVar8;
  int iVar9;
  int unaff_r5;
  int iVar10;
  uint unaff_r6;
  short *psVar11;
  uint uVar12;
  int unaff_r8;
  undefined1 in_q0 [16];
  undefined1 auVar13 [16];
  undefined8 in_d6;
  undefined8 unaff_d9;
  
  do {
    *(char *)(param_1 + 0x15) = (char)param_3;
    *(char *)(unaff_r6 + 0x11) = (char)unaff_r4;
    uVar12 = *(uint *)(unaff_r5 + 100);
    *(int *)(unaff_r4 + 0x50) = param_1;
    *(uint *)(unaff_r6 + 0x54) = unaff_r6;
    *(char *)(unaff_r5 + 0x11) = (char)unaff_r6;
    iVar10 = iRam0e089f68;
    iVar5 = *(int *)(unaff_r4 + 0x14);
    iVar7 = *(int *)(param_3 + 4);
    *(uint *)(unaff_r6 + 0x54) = param_3;
    *(int *)(iVar7 + 0x44) = iVar5;
    uVar6 = FUN_0e089ef2;
    *(int *)(iVar7 + 0x54) = iVar10;
    *(undefined4 *)(iVar5 + 0x70) = uVar6;
    uVar6 = *(undefined4 *)(iVar7 + 0x44);
    *(char *)(iVar10 + 0x19) = (char)uVar6;
    iVar5 = *(int *)(param_3 + 4);
    *(uint *)(unaff_r6 + 0x54) = param_3;
    *(undefined4 *)(iVar5 + 0x44) = uVar6;
    iVar5 = FUN_0e089f08;
    iVar10 = iVar10 + unaff_r8;
    *(undefined4 *)(FUN_0e089f08 + 0x50) = 0x65;
    *(uint *)(iVar5 + 100) = unaff_r6;
    *(int *)(iVar5 + 0x34) = iVar10;
    *(undefined1 *)(unaff_r6 + 9) = 0x74;
    *(uint *)(iVar10 + 0x34) = uVar12;
    uVar3 = (undefined1)iVar10;
    *(undefined1 *)(iVar5 + 0xd) = uVar3;
    iVar5 = *(int *)(param_3 + 4);
    *(uint *)(unaff_r6 + 0x54) = param_3;
    *(undefined4 *)(iVar5 + 0x44) = uVar6;
    *(undefined2 *)(iVar5 + 0x73) = 0x73;
    *(int *)(iVar10 + 0x54) = iVar5;
    *(undefined1 *)(iVar5 + 1) = uVar3;
    uVar6 = *(undefined4 *)(iVar5 + 0x34);
    *(undefined1 *)(iVar5 + 0x15) = uVar3;
    iVar7 = *(int *)(iVar5 + 4);
    *(int *)(iVar5 + 0x34) = iVar10;
    iVar8 = *(int *)(param_3 + 4);
    *(uint *)(unaff_r6 + 0x54) = param_3;
    *(undefined4 *)(iVar8 + 0x44) = uVar6;
    *(undefined2 *)(iVar8 + 0x6b) = 0x6b;
    iVar5 = iRam0e08a080;
    *(uint *)(iVar7 + iRam0e08a080) = uVar12;
    *(uint *)(unaff_r6 + 0x54) = param_3;
    *(undefined4 *)(unaff_r6 + 0x14) = 0x6b;
    *(uint *)(unaff_r6 + 0x54) = param_3;
    *(char *)(iVar7 + iVar5) = (char)uVar12;
    *(undefined1 *)(iVar10 + 9) = 0x6b;
    *(int *)(iVar8 + 0x14) = iVar10;
    iVar9 = iVar8 * 2;
    *(int *)(iVar10 + 0x14) = iVar10;
    *(char *)(iVar9 + 9) = (char)iVar7;
    *(int *)(iVar5 + 0x14) = iVar10;
    iVar5 = *(int *)(iVar10 + 100);
    *(undefined1 *)(iVar9 + 0x6f) = 0x6f;
    *(undefined1 *)(iVar10 + 9) = 0x6f;
    *(int *)(iVar9 + 0x14) = iVar10;
    *(undefined1 *)(unaff_r6 + 0x11) = *(undefined1 *)(unaff_r6 + 5);
    unaff_r5 = *(int *)(iVar8 * 4 + 0x54);
    *(uint *)(unaff_r5 + 0x44) = uVar12;
    iVar10 = *(int *)(param_3 + 4);
    *(uint *)(unaff_r6 + 0x54) = param_3;
    *(int *)(iVar10 + 0x44) = iVar5;
    uRam000000ca = 0x65;
    param_3 = *(uint *)(unaff_r6 + 0x74);
    iVar7 = *(int *)(unaff_r6 + 0x74);
    iVar10 = *(int *)(iVar7 + 0x54);
    *(undefined1 *)(unaff_r6 + 9) = 100;
    *(uint *)(unaff_r5 + 0x34) = uVar12;
    *(char *)(iVar7 + 0xd) = (char)unaff_r5;
    psVar4 = (short *)0x73;
    do {
      psVar11 = psVar4;
      iVar7 = *(int *)(param_3 + 4);
      *(uint *)(unaff_r6 + 0x54) = param_3;
      *(int *)(iVar7 + 0x44) = iVar5;
      *(short *)((int)psVar11 * 2) = (short)psVar11;
      unaff_r6 = (uint)*(short *)((int)psVar11 + unaff_r5);
      *(int *)(unaff_r6 + 0x54) = iVar7;
      *(char *)(unaff_r6 + 0x11) = (char)iVar10;
      *(char *)(iVar10 + iVar5) = (char)uVar12;
      *(char *)(unaff_r5 + 9) = (char)psVar11;
      *(int *)(iVar7 + 0x14) = unaff_r5;
      psVar4 = (short *)((int)psVar11 * 0x10);
      uVar12 = ((uint)psVar11 & 0xfffffff) >> 0x14;
      if ((((uint)psVar11 & 0xfffffff) >> 0x13 & 1) == 0 || uVar12 == 0) goto LAB_0e089ec2;
      if ((((uint)psVar11 & 0xfffffff) >> 0x13 & 1) != 0 && ((uint)psVar11 & 0xfffffff) >> 0x14 != 0
         ) {
        iVar5 = (int)psVar11 * 0x8000000;
        *(undefined2 *)(iVar5 + 0x28) = 0xa21c;
        *(undefined1 *)(iVar5 + 0x14) = 0x1c;
        *(short *)(iVar5 + 8) = (short)(iVar5 >> 0x16);
        *(undefined2 *)(iVar5 + 8) = 0;
        *(int *)iVar5 = iVar5;
        auVar13 = VectorAdd(in_q0,unaff_d9,4,1);
        VectorRoundShiftLeft(auVar13._0_8_,4,in_d6);
        *(undefined2 *)(uVar12 * 0x40000 + 8) = 0;
        _MasterStackPointer = uVar12 * 0x40000;
                    /* WARNING: Bad instruction - Truncating control flow here */
        halt_baddata();
      }
      unaff_r6 = ((uint)psVar11 & 0xfffffff) >> 0x14;
    } while ((((uint)psVar11 & 0xfffffff) >> 0x13 & 1) == 0 || unaff_r6 == 0);
    psVar11 = (short *)(((uint)psVar11 & 0xfffffff) >> 0x14);
    uVar3 = SUB41(psVar4,0);
    *(undefined1 *)((int)psVar4 + 0x13) = uVar3;
    sVar1 = *psVar11;
    *(undefined1 *)((int)psVar4 + 0x13) = 0;
    *(undefined1 *)(*psVar11 + 0x13) = uVar3;
    *psVar4 = 0;
    uRam00000013 = 0;
    *psVar4 = 0;
    sVar2 = *psVar11;
    *(undefined1 *)(((int)sVar1 >> 0x20) + 0x13) = uVar3;
    *psVar4 = sVar2;
    *(undefined1 *)(((int)sVar1 >> 0x20) + 0x13) = 0;
    iVar5 = *(int *)(*(int *)(_Reset + 8) + 4);
    uVar12 = **(uint **)(iVar5 + 8) >> 0x18;
    _MemManage = 0;
    _Reserved2 = 0;
    param_3 = (uint)_Reserved5;
    unaff_r6 = (uint)*(short *)(*(int *)(iVar5 + 4) + *(int *)(_Reset + 0xc));
    iVar10 = *(int *)(_Reset + 0xc) * 0x100;
    unaff_r5 = uVar12 * 2;
    *(uint *)(iVar10 + 0x14) = param_3;
    *(undefined1 *)(unaff_r6 + 0x11) = 0;
    *(char *)(iVar10 + 9) = (char)unaff_r5;
    iVar5 = (int)*(short *)(uVar12 * 3);
    *(int *)(iVar10 + 0x44) = iVar5;
    *(uint *)(unaff_r6 + 0x54) = param_3;
    *(int *)(*(int *)(unaff_r6 + 4) + 0x44) = iVar5;
LAB_0e089ec2:
    *(char *)(unaff_r6 + 0x11) = (char)unaff_r5;
    *(char *)(*(int *)(unaff_r5 + 0x14) + 0x11) = (char)unaff_r6;
    *(uint *)(unaff_r5 + 100) = uVar12;
    param_1 = 0x66;
    unaff_r4 = *(int *)(param_3 + 4);
    *(uint *)(unaff_r6 + 0x54) = param_3;
    *(int *)(unaff_r4 + 0x44) = iVar5;
  } while( true );
}

