
/* WARNING: Control flow encountered bad instruction data */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0e089f74(int param_1,int param_2)

{
  short sVar1;
  short sVar2;
  undefined1 uVar3;
  short *psVar4;
  undefined4 uVar5;
  uint uVar6;
  int iVar7;
  int iVar8;
  int iVar9;
  int iVar10;
  int iVar11;
  int unaff_r5;
  uint unaff_r6;
  short *psVar12;
  uint unaff_r7;
  int unaff_r8;
  undefined1 in_q0 [16];
  undefined1 auVar13 [16];
  undefined8 in_d6;
  undefined8 unaff_d9;
  
  do {
    *(int *)(param_1 * 2) = param_1;
    uVar6 = *(uint *)(unaff_r6 + 0x74);
    iVar11 = *(int *)(unaff_r6 + 0x74);
    iVar7 = *(int *)(iVar11 + 0x54);
    *(undefined1 *)(unaff_r6 + 9) = 100;
    *(uint *)(unaff_r5 + 0x34) = unaff_r7;
    *(char *)(iVar11 + 0xd) = (char)unaff_r5;
    psVar4 = (short *)0x73;
    do {
      psVar12 = psVar4;
      iVar11 = *(int *)(uVar6 + 4);
      *(uint *)(unaff_r6 + 0x54) = uVar6;
      *(int *)(iVar11 + 0x44) = param_2;
      *(short *)((int)psVar12 * 2) = (short)psVar12;
      unaff_r6 = (uint)*(short *)((int)psVar12 + unaff_r5);
      *(int *)(unaff_r6 + 0x54) = iVar11;
      *(char *)(unaff_r6 + 0x11) = (char)iVar7;
      *(char *)(iVar7 + param_2) = (char)unaff_r7;
      *(char *)(unaff_r5 + 9) = (char)psVar12;
      *(int *)(iVar11 + 0x14) = unaff_r5;
      psVar4 = (short *)((int)psVar12 * 0x10);
      unaff_r7 = ((uint)psVar12 & 0xfffffff) >> 0x14;
      if ((((uint)psVar12 & 0xfffffff) >> 0x13 & 1) == 0 || unaff_r7 == 0) goto LAB_0e089ec2;
      if ((((uint)psVar12 & 0xfffffff) >> 0x13 & 1) != 0 && ((uint)psVar12 & 0xfffffff) >> 0x14 != 0
         ) {
        iVar7 = (int)psVar12 * 0x8000000;
        *(undefined2 *)(iVar7 + 0x28) = 0xa21c;
        *(undefined1 *)(iVar7 + 0x14) = 0x1c;
        *(short *)(iVar7 + 8) = (short)(iVar7 >> 0x16);
        *(undefined2 *)(iVar7 + 8) = 0;
        *(int *)iVar7 = iVar7;
        auVar13 = VectorAdd(in_q0,unaff_d9,4,1);
        VectorRoundShiftLeft(auVar13._0_8_,4,in_d6);
        *(undefined2 *)(unaff_r7 * 0x40000 + 8) = 0;
        _MasterStackPointer = unaff_r7 * 0x40000;
                    /* WARNING: Bad instruction - Truncating control flow here */
        halt_baddata();
      }
      unaff_r6 = ((uint)psVar12 & 0xfffffff) >> 0x14;
    } while ((((uint)psVar12 & 0xfffffff) >> 0x13 & 1) == 0 || unaff_r6 == 0);
    psVar12 = (short *)(((uint)psVar12 & 0xfffffff) >> 0x14);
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
    iVar7 = *(int *)(*(int *)(_Reset + 8) + 4);
    unaff_r7 = **(uint **)(iVar7 + 8) >> 0x18;
    _MemManage = 0;
    _Reserved2 = 0;
    uVar6 = (uint)_Reserved5;
    unaff_r6 = (uint)*(short *)(*(int *)(iVar7 + 4) + *(int *)(_Reset + 0xc));
    iVar7 = *(int *)(_Reset + 0xc) * 0x100;
    unaff_r5 = unaff_r7 * 2;
    *(uint *)(iVar7 + 0x14) = uVar6;
    *(undefined1 *)(unaff_r6 + 0x11) = 0;
    *(char *)(iVar7 + 9) = (char)unaff_r5;
    param_2 = (int)*(short *)(unaff_r7 * 3);
    *(int *)(iVar7 + 0x44) = param_2;
    *(uint *)(unaff_r6 + 0x54) = uVar6;
    *(int *)(*(int *)(unaff_r6 + 4) + 0x44) = param_2;
LAB_0e089ec2:
    *(char *)(unaff_r6 + 0x11) = (char)unaff_r5;
    *(char *)(*(int *)(unaff_r5 + 0x14) + 0x11) = (char)unaff_r6;
    *(uint *)(unaff_r5 + 100) = unaff_r7;
    iVar7 = *(int *)(uVar6 + 4);
    *(uint *)(unaff_r6 + 0x54) = uVar6;
    *(int *)(iVar7 + 0x44) = param_2;
    uRam0000007b = (undefined1)uVar6;
    *(char *)(unaff_r6 + 0x11) = (char)iVar7;
    unaff_r7 = *(uint *)(unaff_r5 + 100);
    *(undefined4 *)(iVar7 + 0x50) = 0x66;
    *(uint *)(unaff_r6 + 0x54) = unaff_r6;
    *(char *)(unaff_r5 + 0x11) = (char)unaff_r6;
    iVar11 = iRam0e089f68;
    iVar7 = *(int *)(iVar7 + 0x14);
    iVar8 = *(int *)(uVar6 + 4);
    *(uint *)(unaff_r6 + 0x54) = uVar6;
    *(int *)(iVar8 + 0x44) = iVar7;
    uVar5 = FUN_0e089ef2;
    *(int *)(iVar8 + 0x54) = iVar11;
    *(undefined4 *)(iVar7 + 0x70) = uVar5;
    uVar5 = *(undefined4 *)(iVar8 + 0x44);
    *(char *)(iVar11 + 0x19) = (char)uVar5;
    iVar7 = *(int *)(uVar6 + 4);
    *(uint *)(unaff_r6 + 0x54) = uVar6;
    *(undefined4 *)(iVar7 + 0x44) = uVar5;
    iVar7 = FUN_0e089f08;
    iVar11 = iVar11 + unaff_r8;
    *(undefined4 *)(FUN_0e089f08 + 0x50) = 0x65;
    *(uint *)(iVar7 + 100) = unaff_r6;
    *(int *)(iVar7 + 0x34) = iVar11;
    *(undefined1 *)(unaff_r6 + 9) = 0x74;
    *(uint *)(iVar11 + 0x34) = unaff_r7;
    uVar3 = (undefined1)iVar11;
    *(undefined1 *)(iVar7 + 0xd) = uVar3;
    iVar7 = *(int *)(uVar6 + 4);
    *(uint *)(unaff_r6 + 0x54) = uVar6;
    *(undefined4 *)(iVar7 + 0x44) = uVar5;
    *(undefined2 *)(iVar7 + 0x73) = 0x73;
    *(int *)(iVar11 + 0x54) = iVar7;
    *(undefined1 *)(iVar7 + 1) = uVar3;
    uVar5 = *(undefined4 *)(iVar7 + 0x34);
    *(undefined1 *)(iVar7 + 0x15) = uVar3;
    iVar8 = *(int *)(iVar7 + 4);
    *(int *)(iVar7 + 0x34) = iVar11;
    iVar9 = *(int *)(uVar6 + 4);
    *(uint *)(unaff_r6 + 0x54) = uVar6;
    *(undefined4 *)(iVar9 + 0x44) = uVar5;
    *(undefined2 *)(iVar9 + 0x6b) = 0x6b;
    iVar7 = iRam0e08a080;
    *(uint *)(iVar8 + iRam0e08a080) = unaff_r7;
    *(uint *)(unaff_r6 + 0x54) = uVar6;
    *(undefined4 *)(unaff_r6 + 0x14) = 0x6b;
    *(uint *)(unaff_r6 + 0x54) = uVar6;
    *(char *)(iVar8 + iVar7) = (char)unaff_r7;
    *(undefined1 *)(iVar11 + 9) = 0x6b;
    *(int *)(iVar9 + 0x14) = iVar11;
    iVar10 = iVar9 * 2;
    *(int *)(iVar11 + 0x14) = iVar11;
    *(char *)(iVar10 + 9) = (char)iVar8;
    *(int *)(iVar7 + 0x14) = iVar11;
    param_2 = *(int *)(iVar11 + 100);
    *(undefined1 *)(iVar10 + 0x6f) = 0x6f;
    *(undefined1 *)(iVar11 + 9) = 0x6f;
    *(int *)(iVar10 + 0x14) = iVar11;
    *(undefined1 *)(unaff_r6 + 0x11) = *(undefined1 *)(unaff_r6 + 5);
    unaff_r5 = *(int *)(iVar9 * 4 + 0x54);
    *(uint *)(unaff_r5 + 0x44) = unaff_r7;
    param_1 = 0x65;
    iVar7 = *(int *)(uVar6 + 4);
    *(uint *)(unaff_r6 + 0x54) = uVar6;
    *(int *)(iVar7 + 0x44) = param_2;
  } while( true );
}

