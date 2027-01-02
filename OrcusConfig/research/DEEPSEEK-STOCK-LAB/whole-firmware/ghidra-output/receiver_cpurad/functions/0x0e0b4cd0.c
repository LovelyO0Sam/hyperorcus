
undefined4 FUN_0e0b4cd0(int param_1)

{
  char *pcVar1;
  int *piVar2;
  int iVar3;
  
  pcVar1 = DAT_0e0b4d40;
  iVar3 = *(int *)(param_1 + 4);
  piVar2 = *(int **)(param_1 + 0x10);
  if (*DAT_0e0b4d40 == '\0') {
    FUN_0e0c2316(DAT_0e0b4d44);
    FUN_0e0bba18(DAT_0e0b4d44,DAT_0e0b4d48,0x200,0xffffffff,0);
    *pcVar1 = '\x01';
  }
  *piVar2 = iVar3;
  *(bool *)(piVar2 + 0x32) = *(uint *)(iVar3 + 0x14) < *(uint *)(iVar3 + 0x20);
  FUN_0e0c2034(piVar2 + 0x11);
  FUN_0e0c2282(piVar2 + 0x16,DAT_0e0b4d4c);
  FUN_0e0c2186(piVar2 + 0x1a,0,1);
  piVar2[0x2f] = -1;
  piVar2[0x30] = -1;
  piVar2[0x2e] = -1;
  return 0;
}

