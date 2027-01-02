
void FUN_0e07ddb8(int param_1)

{
  int iVar1;
  int extraout_r1;
  int iVar2;
  int *piVar3;
  
  if (*(char *)(param_1 + 0xd) < '\0') {
    *(byte *)(param_1 + 0xd) = *(byte *)(param_1 + 0xd) & 0x7f;
    FUN_0e085a5e();
    param_1 = extraout_r1;
  }
  iVar1 = DAT_0e07de08;
  piVar3 = *(int **)(DAT_0e07de08 + 0x1c);
  iVar2 = *(int *)(DAT_0e07de08 + 8);
  if ((piVar3 == (int *)(DAT_0e07de08 + 0x1c)) || (piVar3 == (int *)0x0)) {
    piVar3 = *(int **)(DAT_0e07de08 + 0xc);
  }
  if ((((iVar2 == param_1) || ((*(byte *)(iVar2 + 0xd) & 0x1f) != 0)) ||
      (*(ushort *)(iVar2 + 0xe) < 0x80)) || (*(int *)((int)piVar3 + 0x18) != 0)) {
    if ((int *)iVar2 != piVar3) {
      FUN_0e07e560(piVar3);
    }
    iVar2 = (int)piVar3;
  }
  *(int *)(iVar1 + 0x18) = iVar2;
  return;
}

