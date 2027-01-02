
void FUN_0e06ab78(void)

{
  int iVar1;
  char cVar2;
  undefined4 extraout_r1;
  undefined4 extraout_r2;
  undefined4 in_r3;
  
  iVar1 = DAT_0e06abd8;
  FUN_0e075828(0x134);
  FUN_0e069d30();
  FUN_0e069e08();
  FUN_0e069c1c(*(undefined2 *)(iVar1 + 0x3b));
  cVar2 = FUN_0e08031e(DAT_0e06abdc);
  if (cVar2 != '\x01') {
    if (cVar2 == '\x02') {
      FUN_0e06a8bc();
    }
    else if (cVar2 == '\0') {
      FUN_0e06a8bc();
      *DAT_0e06abe0 = 0;
      FUN_0e06a558(1);
      *DAT_0e06abe4 = 0;
      FUN_0e069bec();
    }
  }
  FUN_0e069c1c(*(undefined2 *)(iVar1 + 0x42));
  FUN_0e069c1c(*(undefined2 *)(iVar1 + 0x49),extraout_r1,extraout_r2,in_r3);
  return;
}

