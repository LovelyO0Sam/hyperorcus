
void FUN_0e06ed58(void)

{
  byte extraout_var;
  int iVar1;
  byte bVar2;
  
  FUN_0e075154(DAT_0e06ed78);
  bVar2 = extraout_var >> 7;
  iVar1 = FUN_0e075154(DAT_0e06ed7c);
  if (iVar1 < 0) {
    bVar2 = extraout_var >> 7 | 2;
  }
  *DAT_0e06ed80 = bVar2;
  return;
}

