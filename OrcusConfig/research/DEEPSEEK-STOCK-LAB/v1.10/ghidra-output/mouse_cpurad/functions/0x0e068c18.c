
void FUN_0e068c18(void)

{
  int iVar1;
  int iVar2;
  undefined2 local_1c;
  undefined2 local_1a;
  undefined1 auStack_18 [2];
  undefined1 auStack_16 [2];
  undefined2 local_14;
  undefined2 local_12 [3];
  
  iVar1 = DAT_0e068c90;
  *DAT_0e068c8c = 1;
  FUN_0e068a5c();
  iVar2 = FUN_0e06899c(*(undefined1 *)(iVar1 + 4));
  if (iVar2 == 0) {
    FUN_0e068a90();
  }
  else {
    FUN_0e068b0c(*(undefined1 *)(iVar1 + 4));
  }
  iVar2 = DAT_0e068c94;
  if ((*(int *)(DAT_0e068c94 + 4) != 0) && (*(int *)(*(int *)(DAT_0e068c94 + 4) + 0x13) != 0)) {
    FUN_0e0689c8(*(undefined1 *)(iVar1 + 4),&local_1c,&local_1a,auStack_18,auStack_16);
    local_14 = local_1c;
    local_12[0] = local_1a;
    FUN_0e0730e4(local_1c,local_1a,&local_14,local_12);
    (**(code **)(*(int *)(iVar2 + 4) + 0x13))(local_14,local_12[0]);
  }
  return;
}

