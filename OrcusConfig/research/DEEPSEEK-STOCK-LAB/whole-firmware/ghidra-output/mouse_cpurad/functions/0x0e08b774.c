
void FUN_0e08b774(undefined4 param_1,undefined4 param_2)

{
  char *pcVar1;
  
  pcVar1 = DAT_0e08b7a8;
  if (*DAT_0e08b7a8 == '\0') {
    thunk_FUN_0e08864a(DAT_0e08b7ac,0,0x40);
    thunk_FUN_0e0885fc(DAT_0e08b7ac,param_1,param_2);
    *pcVar1 = '\x01';
    (*DAT_0e08f234)(DAT_0e08b7b0);
    return;
  }
  return;
}

