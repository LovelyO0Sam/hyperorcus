
int FUN_0e075380(int param_1,int param_2)

{
  int iVar1;
  int iVar2;
  int iVar3;
  
  iVar2 = DAT_0e0753b8;
  iVar1 = DAT_0e0753b4;
  iVar3 = DAT_0e0753b4 + DAT_0e0753b8;
  param_2 = param_2 - iVar3;
  FUN_0e088668(param_2,DAT_0e0753bc,DAT_0e0753b4);
  FUN_0e0886b6(param_2 + iVar1,0,iVar2);
  *(int *)(param_1 + 0x80) = param_2 + -8;
  return iVar3 + 8;
}

