
void FUN_0e08246e(int param_1,uint param_2)

{
  int iVar1;
  bool bVar2;
  
  iVar1 = FUN_0e082b64(*(undefined4 *)(param_1 + 0x18));
  if (iVar1 == 0) {
    bVar2 = (param_2 & 0x80) != 0;
    if (bVar2) {
      param_2 = param_2 & 0xffffff7f;
    }
    if (bVar2) {
      param_2 = param_2 + 0x10;
    }
    *(uint *)(param_1 + 0x38) = 1 << (param_2 & 0xff) | *(uint *)(param_1 + 0x38);
  }
  return;
}

