
int FUN_0e075358(int param_1,int param_2)

{
  int iVar1;
  int iVar2;
  int iVar3;
  
  iVar2 = DAT_0e075390;
  iVar1 = DAT_0e07538c;
  iVar3 = DAT_0e07538c + DAT_0e075390;
  param_2 = param_2 - iVar3;
  FUN_0e0885fc(param_2,DAT_0e075394,DAT_0e07538c);
  FUN_0e08864a(param_2 + iVar1,0,iVar2);
  *(int *)(param_1 + 0x80) = param_2 + -8;
  return iVar3 + 8;
}

