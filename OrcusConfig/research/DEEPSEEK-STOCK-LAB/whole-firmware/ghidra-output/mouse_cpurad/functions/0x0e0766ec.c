
int FUN_0e0766ec(void)

{
  int iVar1;
  undefined8 uVar2;
  undefined1 auStack_2c [4];
  undefined4 local_28;
  undefined4 local_24;
  int local_20;
  undefined1 auStack_1c [16];
  int local_c;
  
  local_20 = FUN_0e0859e0();
  if ((local_20 == 0) && (*DAT_0e07673c == '\x02')) {
    FUN_0e085802(auStack_1c,0,1);
    local_28 = DAT_0e076740;
    local_24 = 3;
    uVar2 = FUN_0e080ab0(DAT_0e076744,auStack_2c);
    iVar1 = (int)uVar2;
    if ((-1 < (int)uVar2) &&
       (iVar1 = FUN_0e07d7b8(auStack_1c,(int)((ulonglong)uVar2 >> 0x20),0x7a12,0), -1 < iVar1)) {
      iVar1 = local_c;
    }
  }
  else {
    iVar1 = -0x86;
  }
  return iVar1;
}

