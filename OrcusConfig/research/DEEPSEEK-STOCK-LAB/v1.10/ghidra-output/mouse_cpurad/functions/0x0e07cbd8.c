
void FUN_0e07cbd8(ushort *param_1,undefined4 param_2,undefined4 param_3)

{
  code *pcVar1;
  char cVar2;
  undefined4 local_c;
  undefined4 uStack_8;
  
  pcVar1 = (code *)*DAT_0e07cc0c;
  if (pcVar1 == (code *)0x0) {
    return;
  }
  if (*(char *)(DAT_0e07cc0c + 1) == '\0') {
    return;
  }
  if ((int)((uint)*param_1 << 0x11) < 0) {
    cVar2 = '\x02';
  }
  else {
    cVar2 = (char)param_1[3];
    if ((cVar2 != '\0') && (local_c = param_2, cVar2 != '\x01')) goto LAB_0e07cc00;
  }
  local_c = CONCAT31((int3)((uint)param_2 >> 8),cVar2);
LAB_0e07cc00:
  uStack_8 = param_3;
  (*pcVar1)(&local_c,*(undefined4 *)(param_1 + 1),pcVar1,cVar2,param_1);
  return;
}

