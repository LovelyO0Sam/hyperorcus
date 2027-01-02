
/* WARNING: Control flow encountered bad instruction data */

void FUN_0e0c361c(int param_1,uint param_2,int param_3)

{
  undefined1 uVar1;
  int iVar2;
  int unaff_r4;
  undefined1 *puVar3;
  int unaff_r5;
  int unaff_r6;
  undefined4 unaff_r7;
  int iVar4;
  int unaff_r10;
  undefined8 in_d1;
  undefined8 in_d3;
  
  *(int *)(param_1 + 0x30) = param_1;
  *(char *)(unaff_r6 + 0x15) = (char)param_1;
  *(int *)(unaff_r6 + 0x14) = param_3;
  puVar3 = (undefined1 *)(int)*(short *)(unaff_r4 + unaff_r5);
  *(char *)(unaff_r5 + 1) = (char)param_2;
  iVar2 = (int)puVar3 * 2;
  puVar3[1] = (char)unaff_r5;
  uVar1 = (undefined1)unaff_r6;
  *(undefined1 *)(param_3 + 9) = uVar1;
  *(char *)(unaff_r5 + 0x11) = (char)unaff_r7;
  *(undefined4 *)(unaff_r5 + 0x34) = unaff_r7;
  iVar4 = *(int *)(unaff_r5 + 0x44);
  *(int *)(puVar3 + 0x30) = unaff_r6;
  *(int *)(unaff_r5 + 0x44) = unaff_r5;
  *puVar3 = uVar1;
  *(int *)(puVar3 + 0x54) = iVar2;
  DAT_0000005e = (undefined1)iVar2;
  *(undefined1 *)(unaff_r6 + 0xd) = DAT_0000005e;
  puVar3[unaff_r6] = uVar1;
  *(undefined1 *)(unaff_r5 + 9) = uVar1;
  *(int *)(puVar3 + 0x14) = unaff_r5;
  *(char *)(iVar2 + 0x11) = (char)iVar4;
  *(char *)((int)puVar3 * 2 + 0xd) = (char)unaff_r5;
  iVar2 = *(int *)(unaff_r10 + 4);
  *(int *)(unaff_r6 + 0x54) = unaff_r10;
  *(uint *)(iVar2 + 0x44) = param_2;
  VectorShiftLeft(in_d3,in_d1,1,1);
  iVar2 = iVar2 + param_2 * 2 + (uint)((param_2 >> 3 & 1) != 0);
  *(char *)(iVar4 + 0xd) = (char)param_2;
  *(int *)(unaff_r6 + 0x14) = iVar2;
  *(char *)(unaff_r6 + 0xd) = (char)iVar2 * '\x02';
  *(uint *)(iVar2 + 0x44) = param_2 >> 4;
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}

