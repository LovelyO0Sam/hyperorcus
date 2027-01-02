
void FUN_0e0b25e8(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  char *pcVar1;
  char cVar2;
  undefined4 local_20;
  undefined4 uStack_1c;
  undefined4 local_18;
  undefined4 uStack_14;
  
  local_20 = 0;
  uStack_1c = 0;
  local_18 = param_3;
  uStack_14 = param_4;
  FUN_0e0c2814(&local_18,0,0x10);
  if (*DAT_0e0b2664 != '\0') {
    (*DAT_0e0b2668)(2,&local_20,8);
  }
  cVar2 = '\0';
  pcVar1 = DAT_0e0b266c;
  do {
    if (*pcVar1 != '\0') {
      pcVar1 = DAT_0e0b266c;
      pcVar1[0] = '\0';
      pcVar1[1] = '\0';
      pcVar1[2] = '\0';
      pcVar1[3] = '\0';
      pcVar1[4] = '\0';
      pcVar1[5] = '\0';
      pcVar1[6] = '\0';
      pcVar1[7] = '\0';
      (*DAT_0e0b2670)(3,&local_18);
      break;
    }
    cVar2 = cVar2 + '\x01';
    pcVar1 = pcVar1 + 1;
  } while (cVar2 != '\b');
  if (*DAT_0e0b2674 != '\0' || DAT_0e0b2674[1] != '\0') {
    local_18 = CONCAT31(local_18._1_3_,1);
    (*DAT_0e0b2670)(6,&local_18,3);
  }
  if (*DAT_0e0b2678 != '\0') {
    local_18 = CONCAT31(local_18._1_3_,2);
    (*DAT_0e0b2670)(6,&local_18);
  }
  return;
}

