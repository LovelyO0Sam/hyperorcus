
/* WARNING: Control flow encountered bad instruction data */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0e089f08(undefined4 param_1,undefined4 param_2,uint param_3)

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
  int unaff_r5;
  int iVar10;
  uint unaff_r6;
  short *psVar11;
  uint unaff_r7;
  int unaff_r8;
  undefined1 in_q0 [16];
  undefined1 auVar12 [16];
  undefined8 in_d6;
  undefined8 unaff_d9;
  
  do {
    iVar7 = FUN_0e089f08;
    iVar10 = unaff_r5 + unaff_r8;
    *(undefined4 *)(FUN_0e089f08 + 0x50) = param_1;
    *(uint *)(iVar7 + 100) = unaff_r6;
    *(int *)(iVar7 + 0x34) = iVar10;
    *(undefined1 *)(unaff_r6 + 9) = 0x74;
    *(uint *)(iVar10 + 0x34) = unaff_r7;
    uVar3 = (undefined1)iVar10;
    *(undefined1 *)(iVar7 + 0xd) = uVar3;
    iVar7 = *(int *)(param_3 + 4);
    *(uint *)(unaff_r6 + 0x54) = param_3;
    *(undefined4 *)(iVar7 + 0x44) = param_2;
    *(undefined2 *)(iVar7 + 0x73) = 0x73;
    *(int *)(iVar10 + 0x54) = iVar7;
    *(undefined1 *)(iVar7 + 1) = uVar3;
    uVar5 = *(undefined4 *)(iVar7 + 0x34);
    *(undefined1 *)(iVar7 + 0x15) = uVar3;
    iVar6 = *(int *)(iVar7 + 4);
    *(int *)(iVar7 + 0x34) = iVar10;
    iVar8 = *(int *)(param_3 + 4);
    *(uint *)(unaff_r6 + 0x54) = param_3;
    *(undefined4 *)(iVar8 + 0x44) = uVar5;
    *(undefined2 *)(iVar8 + 0x6b) = 0x6b;
    iVar7 = iRam0e08a080;
    *(uint *)(iVar6 + iRam0e08a080) = unaff_r7;
    *(uint *)(unaff_r6 + 0x54) = param_3;
    *(undefined4 *)(unaff_r6 + 0x14) = 0x6b;
    *(uint *)(unaff_r6 + 0x54) = param_3;
    *(char *)(iVar6 + iVar7) = (char)unaff_r7;
    *(undefined1 *)(iVar10 + 9) = 0x6b;
    *(int *)(iVar8 + 0x14) = iVar10;
    iVar9 = iVar8 * 2;
    *(int *)(iVar10 + 0x14) = iVar10;
    *(char *)(iVar9 + 9) = (char)iVar6;
    *(int *)(iVar7 + 0x14) = iVar10;
    iVar7 = *(int *)(iVar10 + 100);
    *(undefined1 *)(iVar9 + 0x6f) = 0x6f;
    *(undefined1 *)(iVar10 + 9) = 0x6f;
    *(int *)(iVar9 + 0x14) = iVar10;
    *(undefined1 *)(unaff_r6 + 0x11) = *(undefined1 *)(unaff_r6 + 5);
    iVar9 = *(int *)(iVar8 * 4 + 0x54);
    *(uint *)(iVar9 + 0x44) = unaff_r7;
    iVar6 = *(int *)(param_3 + 4);
    *(uint *)(unaff_r6 + 0x54) = param_3;
    *(int *)(iVar6 + 0x44) = iVar7;
    uRam000000ca = 0x65;
    param_3 = *(uint *)(unaff_r6 + 0x74);
    iVar8 = *(int *)(unaff_r6 + 0x74);
    iVar6 = *(int *)(iVar8 + 0x54);
    *(undefined1 *)(unaff_r6 + 9) = 100;
    *(uint *)(iVar9 + 0x34) = unaff_r7;
    *(char *)(iVar8 + 0xd) = (char)iVar9;
    psVar4 = (short *)0x73;
    do {
      psVar11 = psVar4;
      iVar8 = *(int *)(param_3 + 4);
      *(uint *)(unaff_r6 + 0x54) = param_3;
      *(int *)(iVar8 + 0x44) = iVar7;
      *(short *)((int)psVar11 * 2) = (short)psVar11;
      unaff_r6 = (uint)*(short *)((int)psVar11 + iVar9);
      *(int *)(unaff_r6 + 0x54) = iVar8;
      *(char *)(unaff_r6 + 0x11) = (char)iVar6;
      *(char *)(iVar6 + iVar7) = (char)unaff_r7;
      *(char *)(iVar9 + 9) = (char)psVar11;
      *(int *)(iVar8 + 0x14) = iVar9;
      psVar4 = (short *)((int)psVar11 * 0x10);
      unaff_r7 = ((uint)psVar11 & 0xfffffff) >> 0x14;
      if ((((uint)psVar11 & 0xfffffff) >> 0x13 & 1) == 0 || unaff_r7 == 0) goto LAB_0e089ec2;
      if ((((uint)psVar11 & 0xfffffff) >> 0x13 & 1) != 0 && ((uint)psVar11 & 0xfffffff) >> 0x14 != 0
         ) {
        iVar7 = (int)psVar11 * 0x8000000;
        *(undefined2 *)(iVar7 + 0x28) = 0xa21c;
        *(undefined1 *)(iVar7 + 0x14) = 0x1c;
        *(short *)(iVar7 + 8) = (short)(iVar7 >> 0x16);
        *(undefined2 *)(iVar7 + 8) = 0;
        *(int *)iVar7 = iVar7;
        auVar12 = VectorAdd(in_q0,unaff_d9,4,1);
        VectorRoundShiftLeft(auVar12._0_8_,4,in_d6);
        *(undefined2 *)(unaff_r7 * 0x40000 + 8) = 0;
        _MasterStackPointer = unaff_r7 * 0x40000;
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
    iVar7 = *(int *)(*(int *)(_Reset + 8) + 4);
    unaff_r7 = **(uint **)(iVar7 + 8) >> 0x18;
    _MemManage = 0;
    _Reserved2 = 0;
    param_3 = (uint)_Reserved5;
    unaff_r6 = (uint)*(short *)(*(int *)(iVar7 + 4) + *(int *)(_Reset + 0xc));
    iVar6 = *(int *)(_Reset + 0xc) * 0x100;
    iVar9 = unaff_r7 * 2;
    *(uint *)(iVar6 + 0x14) = param_3;
    *(undefined1 *)(unaff_r6 + 0x11) = 0;
    *(char *)(iVar6 + 9) = (char)iVar9;
    iVar7 = (int)*(short *)(unaff_r7 * 3);
    *(int *)(iVar6 + 0x44) = iVar7;
    *(uint *)(unaff_r6 + 0x54) = param_3;
    *(int *)(*(int *)(unaff_r6 + 4) + 0x44) = iVar7;
LAB_0e089ec2:
    *(char *)(unaff_r6 + 0x11) = (char)iVar9;
    *(char *)(*(int *)(iVar9 + 0x14) + 0x11) = (char)unaff_r6;
    *(uint *)(iVar9 + 100) = unaff_r7;
    iVar6 = *(int *)(param_3 + 4);
    *(uint *)(unaff_r6 + 0x54) = param_3;
    *(int *)(iVar6 + 0x44) = iVar7;
    uRam0000007b = (undefined1)param_3;
    *(char *)(unaff_r6 + 0x11) = (char)iVar6;
    unaff_r7 = *(uint *)(iVar9 + 100);
    *(undefined4 *)(iVar6 + 0x50) = 0x66;
    *(uint *)(unaff_r6 + 0x54) = unaff_r6;
    *(char *)(iVar9 + 0x11) = (char)unaff_r6;
    unaff_r5 = iRam0e089f68;
    iVar7 = *(int *)(iVar6 + 0x14);
    iVar6 = *(int *)(param_3 + 4);
    *(uint *)(unaff_r6 + 0x54) = param_3;
    *(int *)(iVar6 + 0x44) = iVar7;
    uVar5 = FUN_0e089ef2;
    *(int *)(iVar6 + 0x54) = unaff_r5;
    *(undefined4 *)(iVar7 + 0x70) = uVar5;
    param_2 = *(undefined4 *)(iVar6 + 0x44);
    *(char *)(unaff_r5 + 0x19) = (char)param_2;
    param_1 = 0x65;
    iVar7 = *(int *)(param_3 + 4);
    *(uint *)(unaff_r6 + 0x54) = param_3;
    *(undefined4 *)(iVar7 + 0x44) = param_2;
  } while( true );
}

