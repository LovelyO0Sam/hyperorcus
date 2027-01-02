
void FUN_0e06893c(int param_1,short *param_2,short *param_3)

{
  int iVar1;
  short sVar2;
  
  if (*DAT_0e06898c == '\0') {
    iVar1 = param_1 * 0xe9 + DAT_0e068998;
    if (*(char *)(iVar1 + 0x5e) == '\0') {
      *param_2 = *(short *)(iVar1 + 0x37);
      sVar2 = *(short *)(iVar1 + 0x39);
    }
    else {
      *param_2 = *(short *)(iVar1 + 0x3b);
      sVar2 = *(short *)(iVar1 + 0x3d);
    }
  }
  else {
    *param_2 = *DAT_0e068990;
    sVar2 = *DAT_0e068994;
  }
  *param_3 = sVar2;
  if ((*param_2 == 0) && (sVar2 == 0)) {
    *param_2 = 0x640;
    *param_3 = 0x640;
  }
  return;
}

