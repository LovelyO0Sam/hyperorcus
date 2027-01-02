
void FUN_0e06ed30(void)

{
  byte extraout_var;
  int iVar1;
  byte bVar2;
  
  FUN_0e07512c(DAT_0e06ed50);
  bVar2 = extraout_var >> 7;
  iVar1 = FUN_0e07512c(DAT_0e06ed54);
  if (iVar1 < 0) {
    bVar2 = extraout_var >> 7 | 2;
  }
  *DAT_0e06ed58 = bVar2;
  return;
}

