
void FUN_0e0734fc(void)

{
  int iVar1;
  undefined4 in_r3;
  longlong lVar2;
  undefined8 uVar3;
  
  if ((*DAT_0e07351c == '\0') ||
     ((iVar1 = FUN_0e0816fe(*DAT_0e073520), iVar1 != 0 && (iVar1 != -0xb)))) {
    return;
  }
  FUN_0e0804e8(DAT_0e06df64,1);
  lVar2 = thunk_FUN_0e07e888();
  uVar3 = FUN_0e0682a8((int)(lVar2 * 1000),(int)((ulonglong)(lVar2 * 1000) >> 0x20),0x7a12,0,in_r3);
  *DAT_0e06df68 = uVar3;
  return;
}

