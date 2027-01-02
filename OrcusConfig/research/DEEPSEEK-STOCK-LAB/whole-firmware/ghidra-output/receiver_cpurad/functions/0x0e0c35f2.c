
/* WARNING: Control flow encountered bad instruction data */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0e0c35f2(int param_1,undefined4 param_2,int param_3,int param_4)

{
  short sVar1;
  short sVar2;
  undefined1 uVar3;
  undefined1 uVar4;
  undefined1 uVar5;
  uint uVar6;
  int unaff_r4;
  int iVar7;
  int iVar8;
  undefined1 *puVar9;
  int unaff_r5;
  int unaff_r6;
  undefined4 unaff_r7;
  int unaff_r10;
  undefined8 in_d1;
  undefined8 in_d3;
  
  *(short *)(param_1 + unaff_r4) = (short)param_1;
  iVar8 = DAT_0e0c3738;
  *(undefined4 *)(param_4 + DAT_0e0c3738) = unaff_r7;
  *(int *)(unaff_r6 + 0x54) = param_3;
  *(int *)(unaff_r6 + 0x14) = param_1;
  *(int *)(unaff_r6 + 0x54) = param_3;
  *(char *)(param_4 + iVar8) = (char)unaff_r7;
  *(char *)(unaff_r5 + 9) = (char)param_1;
  *(int *)(unaff_r4 + 0x14) = unaff_r5;
  iVar7 = unaff_r4 * 2;
  *(int *)(param_3 + iVar8) = param_4;
  sVar1 = *(short *)(iVar8 + unaff_r5);
  uVar6 = (uint)sVar1;
  uVar3 = (undefined1)unaff_r5;
  *(undefined1 *)(unaff_r6 + 1) = uVar3;
  *(int *)(iVar7 + 0x14) = iVar7;
  *(int *)(unaff_r6 + 0x54) = iVar7;
  sVar2 = *(short *)(_DAT_0e0c3790 + unaff_r5);
  iVar8 = *(int *)(param_3 + 4);
  *(int *)(unaff_r6 + 0x54) = param_3;
  *(uint *)(iVar8 + 0x44) = uVar6;
  *(int *)(param_1 + 0x30) = param_1;
  *(char *)(unaff_r6 + 0x15) = (char)param_1;
  *(int *)(unaff_r6 + 0x14) = param_3;
  puVar9 = (undefined1 *)(int)*(short *)(iVar8 + unaff_r5);
  uVar4 = (undefined1)sVar1;
  *(undefined1 *)(unaff_r5 + 1) = uVar4;
  iVar8 = (int)puVar9 * 2;
  puVar9[1] = uVar3;
  uVar5 = (undefined1)unaff_r6;
  *(undefined1 *)(param_3 + 9) = uVar5;
  *(char *)(unaff_r5 + 0x11) = (char)sVar2;
  *(int *)(unaff_r5 + 0x34) = (int)sVar2;
  iVar7 = *(int *)(unaff_r5 + 0x44);
  *(int *)(puVar9 + 0x30) = unaff_r6;
  *(int *)(unaff_r5 + 0x44) = unaff_r5;
  *puVar9 = uVar5;
  *(int *)(puVar9 + 0x54) = iVar8;
  DAT_0000005e = (undefined1)iVar8;
  *(undefined1 *)(unaff_r6 + 0xd) = DAT_0000005e;
  puVar9[unaff_r6] = uVar5;
  *(undefined1 *)(unaff_r5 + 9) = uVar5;
  *(int *)(puVar9 + 0x14) = unaff_r5;
  *(char *)(iVar8 + 0x11) = (char)iVar7;
  *(undefined1 *)((int)puVar9 * 2 + 0xd) = uVar3;
  iVar8 = *(int *)(unaff_r10 + 4);
  *(int *)(unaff_r6 + 0x54) = unaff_r10;
  *(uint *)(iVar8 + 0x44) = uVar6;
  VectorShiftLeft(in_d3,in_d1,1,1);
  iVar8 = iVar8 + uVar6 * 2 + (uint)((uVar6 >> 3 & 1) != 0);
  *(undefined1 *)(iVar7 + 0xd) = uVar4;
  *(int *)(unaff_r6 + 0x14) = iVar8;
  *(char *)(unaff_r6 + 0xd) = (char)iVar8 * '\x02';
  *(uint *)(iVar8 + 0x44) = uVar6 >> 4;
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}

