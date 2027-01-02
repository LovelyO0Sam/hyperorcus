
/* WARNING: Control flow encountered bad instruction data */
/* WARNING: Removing unreachable block (ram,0x0e08a0a6) */
/* WARNING: Removing unreachable block (ram,0x0e08a0aa) */
/* WARNING: Removing unreachable block (ram,0x0e08a0c2) */
/* WARNING: Removing unreachable block (ram,0x0e089ebe) */
/* WARNING: Removing unreachable block (ram,0x0e089ed2) */
/* WARNING: Removing unreachable block (ram,0x0e089f70) */
/* WARNING: Removing unreachable block (ram,0x0e089f80) */
/* WARNING: Removing unreachable block (ram,0x0e089f8a) */
/* WARNING: Removing unreachable block (ram,0x0e089f8c) */
/* WARNING: Removing unreachable block (ram,0x0e089fae) */
/* WARNING: Removing unreachable block (ram,0x0e089fb0) */
/* WARNING: Removing unreachable block (ram,0x0e089fb2) */
/* WARNING: Removing unreachable block (ram,0x0e089fb4) */
/* WARNING: Removing unreachable block (ram,0x0e089fb6) */
/* WARNING: Removing unreachable block (ram,0x0e089fc2) */
/* WARNING: Removing unreachable block (ram,0x0e089fc6) */
/* WARNING: Removing unreachable block (ram,0x0e089fc8) */
/* WARNING: Removing unreachable block (ram,0x0e089fca) */
/* WARNING: Removing unreachable block (ram,0x0e089fcc) */
/* WARNING: Removing unreachable block (ram,0x0e08a136) */

void FUN_0e08a064(int param_1,int param_2)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  int iVar4;
  int iVar5;
  int iVar6;
  int iVar7;
  int unaff_r5;
  int unaff_r6;
  undefined4 unaff_r7;
  int unaff_r8;
  
  do {
    *(int *)(param_1 * 2) = param_1;
    iVar2 = *(int *)(unaff_r6 + 0x74);
    iVar6 = *(int *)(unaff_r6 + 0x74);
    iVar3 = *(int *)(iVar6 + 0x54);
    *(undefined1 *)(unaff_r6 + 9) = 100;
    *(undefined4 *)(unaff_r5 + 0x34) = unaff_r7;
    *(char *)(iVar6 + 0xd) = (char)unaff_r5;
    iVar6 = *(int *)(iVar2 + 4);
    *(int *)(unaff_r6 + 0x54) = iVar2;
    *(int *)(iVar6 + 0x44) = param_2;
    unaff_r6 = (int)*(short *)(unaff_r5 + 0x73);
    *(int *)(unaff_r6 + 0x54) = iVar6;
    *(char *)(unaff_r6 + 0x11) = (char)iVar3;
    *(char *)(iVar3 + param_2) = (char)unaff_r7;
    *(undefined1 *)(unaff_r5 + 9) = 0x73;
    *(int *)(iVar6 + 0x14) = unaff_r5;
    unaff_r7 = 0;
    iVar7 = unaff_r5 + unaff_r8;
    *(undefined1 *)(unaff_r6 + 9) = 0x74;
    *(undefined4 *)(iVar7 + 0x34) = 0;
    iVar3 = *(int *)(iVar2 + 4);
    *(int *)(unaff_r6 + 0x54) = iVar2;
    *(int *)(iVar3 + 0x44) = param_2;
    *(undefined2 *)(iVar3 + 0x73) = 0x73;
    *(int *)(iVar7 + 0x54) = iVar3;
    *(char *)(iVar3 + 1) = (char)iVar7;
    uVar1 = *(undefined4 *)(iVar3 + 0x34);
    *(char *)(iVar3 + 0x15) = (char)iVar7;
    iVar6 = *(int *)(iVar3 + 4);
    *(int *)(iVar3 + 0x34) = iVar7;
    iVar4 = *(int *)(iVar2 + 4);
    *(int *)(unaff_r6 + 0x54) = iVar2;
    *(undefined4 *)(iVar4 + 0x44) = uVar1;
    *(undefined2 *)(iVar4 + 0x6b) = 0x6b;
    iVar3 = iRam0e08a170;
    *(undefined4 *)(iVar6 + iRam0e08a170) = 0;
    *(int *)(unaff_r6 + 0x54) = iVar2;
    *(undefined4 *)(unaff_r6 + 0x14) = 0x6b;
    *(int *)(unaff_r6 + 0x54) = iVar2;
    *(undefined1 *)(iVar6 + iVar3) = 0;
    *(undefined1 *)(iVar7 + 9) = 0x6b;
    *(int *)(iVar4 + 0x14) = iVar7;
    iVar5 = iVar4 * 2;
    *(int *)(iVar7 + 0x14) = iVar7;
    *(char *)(iVar5 + 9) = (char)iVar6;
    *(int *)(iVar3 + 0x14) = iVar7;
    param_2 = *(int *)(iVar7 + 100);
    *(undefined1 *)(iVar5 + 0x6f) = 0x6f;
    *(undefined1 *)(iVar7 + 9) = 0x6f;
    *(int *)(iVar5 + 0x14) = iVar7;
    *(undefined1 *)(unaff_r6 + 0x11) = *(undefined1 *)(unaff_r6 + 5);
    unaff_r5 = *(int *)(iVar4 * 4 + 0x54);
    *(undefined4 *)(unaff_r5 + 0x44) = 0;
    param_1 = 0x65;
    iVar3 = *(int *)(iVar2 + 4);
    *(int *)(unaff_r6 + 0x54) = iVar2;
    *(int *)(iVar3 + 0x44) = param_2;
  } while( true );
}

