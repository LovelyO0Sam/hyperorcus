
undefined4 FUN_0e083b54(int param_1,int param_2)

{
  byte bVar1;
  int iVar2;
  
  bVar1 = *(byte *)(param_2 + 0x18);
  FUN_0e083900(param_1,param_2,1);
  if ((bVar1 & 0x7f) == 0) {
    iVar2 = *(int *)(*(int *)(param_1 + 0x10) + 0xac);
    *(byte *)(iVar2 + 0x36b) = *(byte *)(iVar2 + 0x36b) & 0xfe | bVar1 & 1;
  }
  else {
    *(byte *)(param_2 + 0x14) = *(byte *)(param_2 + 0x14) | 2;
  }
  return 0;
}

