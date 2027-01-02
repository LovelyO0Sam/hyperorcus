
/* WARNING: Control flow encountered bad instruction data */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0e089f90(short *param_1,int param_2,uint param_3,int param_4)

{
  short sVar1;
  short sVar2;
  undefined1 uVar3;
  short *psVar4;
  undefined4 uVar5;
  int iVar6;
  int iVar7;
  int iVar8;
  int iVar9;
  int unaff_r4;
  int iVar10;
  int unaff_r5;
  uint uVar11;
  short *psVar12;
  uint unaff_r7;
  int unaff_r8;
  undefined1 in_q0 [16];
  undefined1 auVar13 [16];
  undefined8 in_d6;
  undefined8 unaff_d9;
  
  do {
    *(short *)((int)param_1 * 2) = (short)param_1;
    uVar11 = (uint)*(short *)((int)param_1 + unaff_r5);
    *(int *)(uVar11 + 0x54) = unaff_r4;
    *(char *)(uVar11 + 0x11) = (char)param_4;
    *(char *)(param_4 + param_2) = (char)unaff_r7;
    *(char *)(unaff_r5 + 9) = (char)param_1;
    *(int *)(unaff_r4 + 0x14) = unaff_r5;
    psVar4 = (short *)((int)param_1 * 0x10);
    unaff_r7 = ((uint)param_1 & 0xfffffff) >> 0x14;
    if ((((uint)param_1 & 0xfffffff) >> 0x13 & 1) == 0 || unaff_r7 == 0) {
LAB_0e089ec2:
      *(char *)(uVar11 + 0x11) = (char)unaff_r5;
      *(char *)(*(int *)(unaff_r5 + 0x14) + 0x11) = (char)uVar11;
      *(uint *)(unaff_r5 + 100) = unaff_r7;
      iVar6 = *(int *)(param_3 + 4);
      *(uint *)(uVar11 + 0x54) = param_3;
      *(int *)(iVar6 + 0x44) = param_2;
      uRam0000007b = (undefined1)param_3;
      *(char *)(uVar11 + 0x11) = (char)iVar6;
      unaff_r7 = *(uint *)(unaff_r5 + 100);
      *(undefined4 *)(iVar6 + 0x50) = 0x66;
      *(uint *)(uVar11 + 0x54) = uVar11;
      *(char *)(unaff_r5 + 0x11) = (char)uVar11;
      iVar10 = iRam0e089f68;
      iVar6 = *(int *)(iVar6 + 0x14);
      iVar7 = *(int *)(param_3 + 4);
      *(uint *)(uVar11 + 0x54) = param_3;
      *(int *)(iVar7 + 0x44) = iVar6;
      uVar5 = FUN_0e089ef2;
      *(int *)(iVar7 + 0x54) = iVar10;
      *(undefined4 *)(iVar6 + 0x70) = uVar5;
      uVar5 = *(undefined4 *)(iVar7 + 0x44);
      *(char *)(iVar10 + 0x19) = (char)uVar5;
      iVar6 = *(int *)(param_3 + 4);
      *(uint *)(uVar11 + 0x54) = param_3;
      *(undefined4 *)(iVar6 + 0x44) = uVar5;
      iVar6 = FUN_0e089f08;
      iVar10 = iVar10 + unaff_r8;
      *(undefined4 *)(FUN_0e089f08 + 0x50) = 0x65;
      *(uint *)(iVar6 + 100) = uVar11;
      *(int *)(iVar6 + 0x34) = iVar10;
      *(undefined1 *)(uVar11 + 9) = 0x74;
      *(uint *)(iVar10 + 0x34) = unaff_r7;
      uVar3 = (undefined1)iVar10;
      *(undefined1 *)(iVar6 + 0xd) = uVar3;
      iVar6 = *(int *)(param_3 + 4);
      *(uint *)(uVar11 + 0x54) = param_3;
      *(undefined4 *)(iVar6 + 0x44) = uVar5;
      *(undefined2 *)(iVar6 + 0x73) = 0x73;
      *(int *)(iVar10 + 0x54) = iVar6;
      *(undefined1 *)(iVar6 + 1) = uVar3;
      uVar5 = *(undefined4 *)(iVar6 + 0x34);
      *(undefined1 *)(iVar6 + 0x15) = uVar3;
      iVar7 = *(int *)(iVar6 + 4);
      *(int *)(iVar6 + 0x34) = iVar10;
      iVar8 = *(int *)(param_3 + 4);
      *(uint *)(uVar11 + 0x54) = param_3;
      *(undefined4 *)(iVar8 + 0x44) = uVar5;
      *(undefined2 *)(iVar8 + 0x6b) = 0x6b;
      iVar6 = iRam0e08a080;
      *(uint *)(iVar7 + iRam0e08a080) = unaff_r7;
      *(uint *)(uVar11 + 0x54) = param_3;
      *(undefined4 *)(uVar11 + 0x14) = 0x6b;
      *(uint *)(uVar11 + 0x54) = param_3;
      *(char *)(iVar7 + iVar6) = (char)unaff_r7;
      *(undefined1 *)(iVar10 + 9) = 0x6b;
      *(int *)(iVar8 + 0x14) = iVar10;
      iVar9 = iVar8 * 2;
      *(int *)(iVar10 + 0x14) = iVar10;
      *(char *)(iVar9 + 9) = (char)iVar7;
      *(int *)(iVar6 + 0x14) = iVar10;
      param_2 = *(int *)(iVar10 + 100);
      *(undefined1 *)(iVar9 + 0x6f) = 0x6f;
      *(undefined1 *)(iVar10 + 9) = 0x6f;
      *(int *)(iVar9 + 0x14) = iVar10;
      *(undefined1 *)(uVar11 + 0x11) = *(undefined1 *)(uVar11 + 5);
      unaff_r5 = *(int *)(iVar8 * 4 + 0x54);
      *(uint *)(unaff_r5 + 0x44) = unaff_r7;
      iVar6 = *(int *)(param_3 + 4);
      *(uint *)(uVar11 + 0x54) = param_3;
      *(int *)(iVar6 + 0x44) = param_2;
      uRam000000ca = 0x65;
      param_3 = *(uint *)(uVar11 + 0x74);
      iVar6 = *(int *)(uVar11 + 0x74);
      param_4 = *(int *)(iVar6 + 0x54);
      *(undefined1 *)(uVar11 + 9) = 100;
      *(uint *)(unaff_r5 + 0x34) = unaff_r7;
      *(char *)(iVar6 + 0xd) = (char)unaff_r5;
      psVar4 = (short *)0x73;
    }
    else {
      if ((((uint)param_1 & 0xfffffff) >> 0x13 & 1) != 0 && ((uint)param_1 & 0xfffffff) >> 0x14 != 0
         ) {
        iVar6 = (int)param_1 * 0x8000000;
        *(undefined2 *)(iVar6 + 0x28) = 0xa21c;
        *(undefined1 *)(iVar6 + 0x14) = 0x1c;
        *(short *)(iVar6 + 8) = (short)(iVar6 >> 0x16);
        *(undefined2 *)(iVar6 + 8) = 0;
        *(int *)iVar6 = iVar6;
        auVar13 = VectorAdd(in_q0,unaff_d9,4,1);
        VectorRoundShiftLeft(auVar13._0_8_,4,in_d6);
        *(undefined2 *)(unaff_r7 * 0x40000 + 8) = 0;
        _MasterStackPointer = unaff_r7 * 0x40000;
                    /* WARNING: Bad instruction - Truncating control flow here */
        halt_baddata();
      }
      uVar11 = ((uint)param_1 & 0xfffffff) >> 0x14;
      if ((((uint)param_1 & 0xfffffff) >> 0x13 & 1) != 0 && uVar11 != 0) {
        psVar12 = (short *)(((uint)param_1 & 0xfffffff) >> 0x14);
        uVar3 = SUB41(psVar4,0);
        *(undefined1 *)((int)psVar4 + 0x13) = uVar3;
        sVar1 = *psVar12;
        *(undefined1 *)((int)psVar4 + 0x13) = 0;
        *(undefined1 *)(*psVar12 + 0x13) = uVar3;
        *psVar4 = 0;
        uRam00000013 = 0;
        *psVar4 = 0;
        sVar2 = *psVar12;
        *(undefined1 *)(((int)sVar1 >> 0x20) + 0x13) = uVar3;
        *psVar4 = sVar2;
        *(undefined1 *)(((int)sVar1 >> 0x20) + 0x13) = 0;
        iVar6 = *(int *)(*(int *)(_Reset + 8) + 4);
        unaff_r7 = **(uint **)(iVar6 + 8) >> 0x18;
        _MemManage = 0;
        _Reserved2 = 0;
        param_3 = (uint)_Reserved5;
        uVar11 = (uint)*(short *)(*(int *)(iVar6 + 4) + *(int *)(_Reset + 0xc));
        iVar6 = *(int *)(_Reset + 0xc) * 0x100;
        unaff_r5 = unaff_r7 * 2;
        *(uint *)(iVar6 + 0x14) = param_3;
        *(undefined1 *)(uVar11 + 0x11) = 0;
        *(char *)(iVar6 + 9) = (char)unaff_r5;
        param_2 = (int)*(short *)(unaff_r7 * 3);
        *(int *)(iVar6 + 0x44) = param_2;
        *(uint *)(uVar11 + 0x54) = param_3;
        *(int *)(*(int *)(uVar11 + 4) + 0x44) = param_2;
        goto LAB_0e089ec2;
      }
    }
    unaff_r4 = *(int *)(param_3 + 4);
    *(uint *)(uVar11 + 0x54) = param_3;
    *(int *)(unaff_r4 + 0x44) = param_2;
    param_1 = psVar4;
  } while( true );
}

