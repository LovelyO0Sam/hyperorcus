
/* WARNING: Control flow encountered bad instruction data */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0e089f3c(int param_1,undefined4 param_2,uint param_3,int param_4)

{
  short sVar1;
  short sVar2;
  undefined1 uVar3;
  short *psVar4;
  undefined4 uVar5;
  int iVar6;
  int unaff_r4;
  int iVar7;
  int iVar8;
  int unaff_r5;
  int iVar9;
  uint unaff_r6;
  short *psVar10;
  uint unaff_r7;
  int unaff_r8;
  undefined1 in_q0 [16];
  undefined1 auVar11 [16];
  undefined8 in_d6;
  undefined8 unaff_d9;
  
  do {
    *(short *)(param_1 + unaff_r4) = (short)param_1;
    iVar6 = iRam0e08a080;
    *(uint *)(param_4 + iRam0e08a080) = unaff_r7;
    *(uint *)(unaff_r6 + 0x54) = param_3;
    *(int *)(unaff_r6 + 0x14) = param_1;
    *(uint *)(unaff_r6 + 0x54) = param_3;
    *(char *)(param_4 + iVar6) = (char)unaff_r7;
    *(char *)(unaff_r5 + 9) = (char)param_1;
    *(int *)(unaff_r4 + 0x14) = unaff_r5;
    iVar7 = unaff_r4 * 2;
    *(int *)(unaff_r5 + 0x14) = unaff_r5;
    *(char *)(iVar7 + 9) = (char)param_4;
    *(int *)(iVar6 + 0x14) = unaff_r5;
    iVar6 = *(int *)(unaff_r5 + 100);
    *(undefined1 *)(iVar7 + 0x6f) = 0x6f;
    *(undefined1 *)(unaff_r5 + 9) = 0x6f;
    *(int *)(iVar7 + 0x14) = unaff_r5;
    *(undefined1 *)(unaff_r6 + 0x11) = *(undefined1 *)(unaff_r6 + 5);
    iVar9 = *(int *)(unaff_r4 * 4 + 0x54);
    *(uint *)(iVar9 + 0x44) = unaff_r7;
    iVar7 = *(int *)(param_3 + 4);
    *(uint *)(unaff_r6 + 0x54) = param_3;
    *(int *)(iVar7 + 0x44) = iVar6;
    uRam000000ca = 0x65;
    param_3 = *(uint *)(unaff_r6 + 0x74);
    iVar8 = *(int *)(unaff_r6 + 0x74);
    iVar7 = *(int *)(iVar8 + 0x54);
    *(undefined1 *)(unaff_r6 + 9) = 100;
    *(uint *)(iVar9 + 0x34) = unaff_r7;
    *(char *)(iVar8 + 0xd) = (char)iVar9;
    psVar4 = (short *)0x73;
    do {
      psVar10 = psVar4;
      iVar8 = *(int *)(param_3 + 4);
      *(uint *)(unaff_r6 + 0x54) = param_3;
      *(int *)(iVar8 + 0x44) = iVar6;
      *(short *)((int)psVar10 * 2) = (short)psVar10;
      unaff_r6 = (uint)*(short *)((int)psVar10 + iVar9);
      *(int *)(unaff_r6 + 0x54) = iVar8;
      *(char *)(unaff_r6 + 0x11) = (char)iVar7;
      *(char *)(iVar7 + iVar6) = (char)unaff_r7;
      *(char *)(iVar9 + 9) = (char)psVar10;
      *(int *)(iVar8 + 0x14) = iVar9;
      psVar4 = (short *)((int)psVar10 * 0x10);
      unaff_r7 = ((uint)psVar10 & 0xfffffff) >> 0x14;
      if ((((uint)psVar10 & 0xfffffff) >> 0x13 & 1) == 0 || unaff_r7 == 0) goto LAB_0e089ec2;
      if ((((uint)psVar10 & 0xfffffff) >> 0x13 & 1) != 0 && ((uint)psVar10 & 0xfffffff) >> 0x14 != 0
         ) {
        iVar6 = (int)psVar10 * 0x8000000;
        *(undefined2 *)(iVar6 + 0x28) = 0xa21c;
        *(undefined1 *)(iVar6 + 0x14) = 0x1c;
        *(short *)(iVar6 + 8) = (short)(iVar6 >> 0x16);
        *(undefined2 *)(iVar6 + 8) = 0;
        *(int *)iVar6 = iVar6;
        auVar11 = VectorAdd(in_q0,unaff_d9,4,1);
        VectorRoundShiftLeft(auVar11._0_8_,4,in_d6);
        *(undefined2 *)(unaff_r7 * 0x40000 + 8) = 0;
        _MasterStackPointer = unaff_r7 * 0x40000;
                    /* WARNING: Bad instruction - Truncating control flow here */
        halt_baddata();
      }
      unaff_r6 = ((uint)psVar10 & 0xfffffff) >> 0x14;
    } while ((((uint)psVar10 & 0xfffffff) >> 0x13 & 1) == 0 || unaff_r6 == 0);
    psVar10 = (short *)(((uint)psVar10 & 0xfffffff) >> 0x14);
    uVar3 = SUB41(psVar4,0);
    *(undefined1 *)((int)psVar4 + 0x13) = uVar3;
    sVar1 = *psVar10;
    *(undefined1 *)((int)psVar4 + 0x13) = 0;
    *(undefined1 *)(*psVar10 + 0x13) = uVar3;
    *psVar4 = 0;
    uRam00000013 = 0;
    *psVar4 = 0;
    sVar2 = *psVar10;
    *(undefined1 *)(((int)sVar1 >> 0x20) + 0x13) = uVar3;
    *psVar4 = sVar2;
    *(undefined1 *)(((int)sVar1 >> 0x20) + 0x13) = 0;
    iVar6 = *(int *)(*(int *)(_Reset + 8) + 4);
    unaff_r7 = **(uint **)(iVar6 + 8) >> 0x18;
    _MemManage = 0;
    _Reserved2 = 0;
    param_3 = (uint)_Reserved5;
    unaff_r6 = (uint)*(short *)(*(int *)(iVar6 + 4) + *(int *)(_Reset + 0xc));
    iVar7 = *(int *)(_Reset + 0xc) * 0x100;
    iVar9 = unaff_r7 * 2;
    *(uint *)(iVar7 + 0x14) = param_3;
    *(undefined1 *)(unaff_r6 + 0x11) = 0;
    *(char *)(iVar7 + 9) = (char)iVar9;
    iVar6 = (int)*(short *)(unaff_r7 * 3);
    *(int *)(iVar7 + 0x44) = iVar6;
    *(uint *)(unaff_r6 + 0x54) = param_3;
    *(int *)(*(int *)(unaff_r6 + 4) + 0x44) = iVar6;
LAB_0e089ec2:
    *(char *)(unaff_r6 + 0x11) = (char)iVar9;
    *(char *)(*(int *)(iVar9 + 0x14) + 0x11) = (char)unaff_r6;
    *(uint *)(iVar9 + 100) = unaff_r7;
    iVar8 = *(int *)(param_3 + 4);
    *(uint *)(unaff_r6 + 0x54) = param_3;
    *(int *)(iVar8 + 0x44) = iVar6;
    uRam0000007b = (undefined1)param_3;
    *(char *)(unaff_r6 + 0x11) = (char)iVar8;
    unaff_r7 = *(uint *)(iVar9 + 100);
    *(undefined4 *)(iVar8 + 0x50) = 0x66;
    *(uint *)(unaff_r6 + 0x54) = unaff_r6;
    *(char *)(iVar9 + 0x11) = (char)unaff_r6;
    iVar7 = iRam0e089f68;
    iVar6 = *(int *)(iVar8 + 0x14);
    iVar8 = *(int *)(param_3 + 4);
    *(uint *)(unaff_r6 + 0x54) = param_3;
    *(int *)(iVar8 + 0x44) = iVar6;
    uVar5 = FUN_0e089ef2;
    *(int *)(iVar8 + 0x54) = iVar7;
    *(undefined4 *)(iVar6 + 0x70) = uVar5;
    uVar5 = *(undefined4 *)(iVar8 + 0x44);
    *(char *)(iVar7 + 0x19) = (char)uVar5;
    iVar6 = *(int *)(param_3 + 4);
    *(uint *)(unaff_r6 + 0x54) = param_3;
    *(undefined4 *)(iVar6 + 0x44) = uVar5;
    iVar6 = FUN_0e089f08;
    unaff_r5 = iVar7 + unaff_r8;
    *(undefined4 *)(FUN_0e089f08 + 0x50) = 0x65;
    *(uint *)(iVar6 + 100) = unaff_r6;
    *(int *)(iVar6 + 0x34) = unaff_r5;
    *(undefined1 *)(unaff_r6 + 9) = 0x74;
    *(uint *)(unaff_r5 + 0x34) = unaff_r7;
    uVar3 = (undefined1)unaff_r5;
    *(undefined1 *)(iVar6 + 0xd) = uVar3;
    iVar6 = *(int *)(param_3 + 4);
    *(uint *)(unaff_r6 + 0x54) = param_3;
    *(undefined4 *)(iVar6 + 0x44) = uVar5;
    *(undefined2 *)(iVar6 + 0x73) = 0x73;
    *(int *)(unaff_r5 + 0x54) = iVar6;
    *(undefined1 *)(iVar6 + 1) = uVar3;
    uVar5 = *(undefined4 *)(iVar6 + 0x34);
    *(undefined1 *)(iVar6 + 0x15) = uVar3;
    param_4 = *(int *)(iVar6 + 4);
    *(int *)(iVar6 + 0x34) = unaff_r5;
    param_1 = 0x6b;
    unaff_r4 = *(int *)(param_3 + 4);
    *(uint *)(unaff_r6 + 0x54) = param_3;
    *(undefined4 *)(unaff_r4 + 0x44) = uVar5;
  } while( true );
}

