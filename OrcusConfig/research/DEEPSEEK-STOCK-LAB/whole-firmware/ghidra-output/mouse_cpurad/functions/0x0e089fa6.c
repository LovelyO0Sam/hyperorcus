
/* WARNING: Control flow encountered bad instruction data */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0e089fa6(short *param_1,int param_2,uint param_3,int param_4)

{
  short sVar1;
  short sVar2;
  undefined1 uVar3;
  undefined4 uVar4;
  int iVar5;
  int iVar6;
  int iVar7;
  int iVar8;
  int iVar9;
  int unaff_r5;
  uint unaff_r6;
  short *psVar10;
  uint uVar11;
  int unaff_r8;
  undefined1 in_q0 [16];
  undefined1 auVar12 [16];
  undefined8 in_d6;
  undefined8 unaff_d9;
  
  do {
    uVar11 = (uint)param_1 >> 0x18;
    if (((uint)param_1 >> 0x17 & 1) == 0 || uVar11 == 0) {
LAB_0e089ec2:
      *(char *)(unaff_r6 + 0x11) = (char)unaff_r5;
      *(char *)(*(int *)(unaff_r5 + 0x14) + 0x11) = (char)unaff_r6;
      *(uint *)(unaff_r5 + 100) = uVar11;
      iVar5 = *(int *)(param_3 + 4);
      *(uint *)(unaff_r6 + 0x54) = param_3;
      *(int *)(iVar5 + 0x44) = param_2;
      uRam0000007b = (undefined1)param_3;
      *(char *)(unaff_r6 + 0x11) = (char)iVar5;
      uVar11 = *(uint *)(unaff_r5 + 100);
      *(undefined4 *)(iVar5 + 0x50) = 0x66;
      *(uint *)(unaff_r6 + 0x54) = unaff_r6;
      *(char *)(unaff_r5 + 0x11) = (char)unaff_r6;
      iVar9 = iRam0e089f68;
      iVar5 = *(int *)(iVar5 + 0x14);
      iVar6 = *(int *)(param_3 + 4);
      *(uint *)(unaff_r6 + 0x54) = param_3;
      *(int *)(iVar6 + 0x44) = iVar5;
      uVar4 = FUN_0e089ef2;
      *(int *)(iVar6 + 0x54) = iVar9;
      *(undefined4 *)(iVar5 + 0x70) = uVar4;
      uVar4 = *(undefined4 *)(iVar6 + 0x44);
      *(char *)(iVar9 + 0x19) = (char)uVar4;
      iVar5 = *(int *)(param_3 + 4);
      *(uint *)(unaff_r6 + 0x54) = param_3;
      *(undefined4 *)(iVar5 + 0x44) = uVar4;
      iVar5 = FUN_0e089f08;
      iVar9 = iVar9 + unaff_r8;
      *(undefined4 *)(FUN_0e089f08 + 0x50) = 0x65;
      *(uint *)(iVar5 + 100) = unaff_r6;
      *(int *)(iVar5 + 0x34) = iVar9;
      *(undefined1 *)(unaff_r6 + 9) = 0x74;
      *(uint *)(iVar9 + 0x34) = uVar11;
      uVar3 = (undefined1)iVar9;
      *(undefined1 *)(iVar5 + 0xd) = uVar3;
      iVar5 = *(int *)(param_3 + 4);
      *(uint *)(unaff_r6 + 0x54) = param_3;
      *(undefined4 *)(iVar5 + 0x44) = uVar4;
      *(undefined2 *)(iVar5 + 0x73) = 0x73;
      *(int *)(iVar9 + 0x54) = iVar5;
      *(undefined1 *)(iVar5 + 1) = uVar3;
      uVar4 = *(undefined4 *)(iVar5 + 0x34);
      *(undefined1 *)(iVar5 + 0x15) = uVar3;
      iVar6 = *(int *)(iVar5 + 4);
      *(int *)(iVar5 + 0x34) = iVar9;
      iVar7 = *(int *)(param_3 + 4);
      *(uint *)(unaff_r6 + 0x54) = param_3;
      *(undefined4 *)(iVar7 + 0x44) = uVar4;
      *(undefined2 *)(iVar7 + 0x6b) = 0x6b;
      iVar5 = iRam0e08a080;
      *(uint *)(iVar6 + iRam0e08a080) = uVar11;
      *(uint *)(unaff_r6 + 0x54) = param_3;
      *(undefined4 *)(unaff_r6 + 0x14) = 0x6b;
      *(uint *)(unaff_r6 + 0x54) = param_3;
      *(char *)(iVar6 + iVar5) = (char)uVar11;
      *(undefined1 *)(iVar9 + 9) = 0x6b;
      *(int *)(iVar7 + 0x14) = iVar9;
      iVar8 = iVar7 * 2;
      *(int *)(iVar9 + 0x14) = iVar9;
      *(char *)(iVar8 + 9) = (char)iVar6;
      *(int *)(iVar5 + 0x14) = iVar9;
      param_2 = *(int *)(iVar9 + 100);
      *(undefined1 *)(iVar8 + 0x6f) = 0x6f;
      *(undefined1 *)(iVar9 + 9) = 0x6f;
      *(int *)(iVar8 + 0x14) = iVar9;
      *(undefined1 *)(unaff_r6 + 0x11) = *(undefined1 *)(unaff_r6 + 5);
      unaff_r5 = *(int *)(iVar7 * 4 + 0x54);
      *(uint *)(unaff_r5 + 0x44) = uVar11;
      iVar5 = *(int *)(param_3 + 4);
      *(uint *)(unaff_r6 + 0x54) = param_3;
      *(int *)(iVar5 + 0x44) = param_2;
      uRam000000ca = 0x65;
      param_3 = *(uint *)(unaff_r6 + 0x74);
      iVar5 = *(int *)(unaff_r6 + 0x74);
      param_4 = *(int *)(iVar5 + 0x54);
      *(undefined1 *)(unaff_r6 + 9) = 100;
      *(uint *)(unaff_r5 + 0x34) = uVar11;
      *(char *)(iVar5 + 0xd) = (char)unaff_r5;
      param_1 = (short *)0x73;
    }
    else {
      if (((uint)param_1 >> 0x17 & 1) != 0 && (uint)param_1 >> 0x18 != 0) {
        iVar5 = (int)param_1 * 0x800000;
        *(undefined2 *)(iVar5 + 0x28) = 0xa21c;
        *(undefined1 *)(iVar5 + 0x14) = 0x1c;
        *(short *)(iVar5 + 8) = (short)(iVar5 >> 0x16);
        *(undefined2 *)(iVar5 + 8) = 0;
        *(int *)iVar5 = iVar5;
        auVar12 = VectorAdd(in_q0,unaff_d9,4,1);
        VectorRoundShiftLeft(auVar12._0_8_,4,in_d6);
        *(undefined2 *)(uVar11 * 0x40000 + 8) = 0;
        _MasterStackPointer = uVar11 * 0x40000;
                    /* WARNING: Bad instruction - Truncating control flow here */
        halt_baddata();
      }
      unaff_r6 = (uint)param_1 >> 0x18;
      if (((uint)param_1 >> 0x17 & 1) != 0 && unaff_r6 != 0) {
        psVar10 = (short *)((uint)param_1 >> 0x18);
        uVar3 = SUB41(param_1,0);
        *(undefined1 *)((int)param_1 + 0x13) = uVar3;
        sVar1 = *psVar10;
        *(undefined1 *)((int)param_1 + 0x13) = 0;
        *(undefined1 *)(*psVar10 + 0x13) = uVar3;
        *param_1 = 0;
        uRam00000013 = 0;
        *param_1 = 0;
        sVar2 = *psVar10;
        *(undefined1 *)(((int)sVar1 >> 0x20) + 0x13) = uVar3;
        *param_1 = sVar2;
        *(undefined1 *)(((int)sVar1 >> 0x20) + 0x13) = 0;
        iVar5 = *(int *)(*(int *)(_Reset + 8) + 4);
        uVar11 = **(uint **)(iVar5 + 8) >> 0x18;
        _MemManage = 0;
        _Reserved2 = 0;
        param_3 = (uint)_Reserved5;
        unaff_r6 = (uint)*(short *)(*(int *)(iVar5 + 4) + *(int *)(_Reset + 0xc));
        iVar5 = *(int *)(_Reset + 0xc) * 0x100;
        unaff_r5 = uVar11 * 2;
        *(uint *)(iVar5 + 0x14) = param_3;
        *(undefined1 *)(unaff_r6 + 0x11) = 0;
        *(char *)(iVar5 + 9) = (char)unaff_r5;
        param_2 = (int)*(short *)(uVar11 * 3);
        *(int *)(iVar5 + 0x44) = param_2;
        *(uint *)(unaff_r6 + 0x54) = param_3;
        *(int *)(*(int *)(unaff_r6 + 4) + 0x44) = param_2;
        goto LAB_0e089ec2;
      }
    }
    iVar5 = *(int *)(param_3 + 4);
    *(uint *)(unaff_r6 + 0x54) = param_3;
    *(int *)(iVar5 + 0x44) = param_2;
    *(short *)((int)param_1 * 2) = (short)param_1;
    unaff_r6 = (uint)*(short *)((int)param_1 + unaff_r5);
    *(int *)(unaff_r6 + 0x54) = iVar5;
    *(char *)(unaff_r6 + 0x11) = (char)param_4;
    *(char *)(param_4 + param_2) = (char)uVar11;
    *(char *)(unaff_r5 + 9) = (char)param_1;
    *(int *)(iVar5 + 0x14) = unaff_r5;
    param_1 = (short *)((int)param_1 << 4);
  } while( true );
}

