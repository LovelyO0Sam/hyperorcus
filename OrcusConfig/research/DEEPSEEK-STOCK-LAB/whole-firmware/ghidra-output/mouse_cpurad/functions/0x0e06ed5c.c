
void FUN_0e06ed5c(undefined4 param_1)

{
  int iVar1;
  char cVar2;
  
  iVar1 = DAT_0e06ed80;
  FUN_0e06eb4c(param_1,DAT_0e06ed80);
  cVar2 = *(char *)(iVar1 + -1) + '\x01';
  *(char *)(iVar1 + -1) = cVar2;
  *(char *)(iVar1 + 0x2e) = cVar2;
  *(undefined4 *)(iVar1 + -5) = DAT_0e06ed84;
  return;
}

