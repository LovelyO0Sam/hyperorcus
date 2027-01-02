
int FUN_0e03ca3c(int param_1,int param_2)

{
  int iVar1;
  int iVar2;
  int iVar3;
  
  iVar2 = DAT_0e03ca74;
  iVar1 = DAT_0e03ca70;
  iVar3 = DAT_0e03ca70 + DAT_0e03ca74;
  param_2 = param_2 - iVar3;
  FUN_0e042fc6(param_2,DAT_0e03ca78,DAT_0e03ca70);
  FUN_0e042fe0(param_2 + iVar1,0,iVar2);
  *(int *)(param_1 + 0x80) = param_2 + -8;
  return iVar3 + 8;
}

